#include "slic3r/Utils/ScrewHole.hpp"
#include "slic3r/Utils/ScrewHoleFeature.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <limits>
#include <map>
#include <stdexcept>
#include <utility>

using namespace Slic3r::ScrewHole;

static void require(bool condition, const char* description)
{
    if (!condition) throw std::runtime_error(description);
}

static double volume(const Mesh& mesh)
{
    double sum = 0.;
    std::map<std::pair<int, int>, std::pair<int, int>> edges;
    for (const auto& t : mesh.triangles) {
        const auto& a = mesh.vertices.at(t[0]);
        const auto& b = mesh.vertices.at(t[1]);
        const auto& c = mesh.vertices.at(t[2]);
        const Point cross{{(b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]),
                           (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]),
                           (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])}};
        require(cross[0]*cross[0]+cross[1]*cross[1]+cross[2]*cross[2] > 1.e-15, "Degenerate triangle");
        sum += a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]);
        for (int i=0;i<3;++i) {
            const int x=t[i], y=t[(i+1)%3];
            auto& edge=edges[std::minmax(x,y)];
            ++edge.first;
            edge.second += x<y ? 1 : -1;
        }
    }
    for (const auto& edge : edges) require(edge.second.first==2 && edge.second.second==0, "Non-manifold or inconsistently wound edge");
    require(sum>0., "Inverted mesh");
    return sum/6.;
}

int main()
{
    constexpr double pi=3.14159265358979323846;
    for (std::size_t size=0;size<standards.size();++size) {
        for (int kind=0;kind<7;++kind) {
            Spec s;
            s.standard=size;
            s.type=static_cast<Type>(kind);
            s.diameter=s.type==Type::Pilot || s.type==Type::Tap ? standards[size].tap : standards[size].clearance;
            s.recess_diameter=s.diameter+4.;
            s.recess_depth=2.;
            s.angle=90.;
            const double actual=volume(make_mesh(s,10.));
            Feature feature{s,10.};
            const auto restored=decode(encode(feature));
            require(restored.has_value() && encode(*restored)==encode(feature),"Screw definition did not round-trip");
            const auto centered=centered_mesh(*restored);
            const auto original_vertices=centered.vertices;
            const auto recovered=recover_legacy(centered,size,s.type);
            require(recovered.has_value(),"Earlier screw cutter was not recovered");
            require(centered.vertices==original_vertices,"Recovery modified the existing mesh");
            require(std::abs(recovered->spec.diameter-s.diameter)<1e-9 && std::abs(recovered->cut_depth-10.)<1e-9,"Recovered dimensions differ");
            if(has_recess(s.type))require(std::abs(recovered->spec.recess_diameter-s.recess_diameter)<1e-9 && std::abs(recess_depth(recovered->spec)-recess_depth(s))<1e-9,"Recovered recess differs");
            Mesh rounded=centered;
            for(auto& point:rounded.vertices)for(auto& value:point)value=double(float(value));
            require(recover_legacy(rounded,size,s.type).has_value(),"Saved float mesh was not recovered");
            rounded.vertices[11][0]+=.02;
            require(!recover_legacy(rounded,size,s.type),"Reshaped cutter was silently reinterpreted");
            rounded=centered;std::swap(rounded.triangles[0][0],rounded.triangles[0][1]);
            require(!recover_legacy(rounded,size,s.type),"Changed topology was silently reinterpreted");
            double bottom=10000.,top=-10000.;
            for(const auto& point:centered.vertices){bottom=std::min(bottom,point[2]-restored->anchor_z());top=std::max(top,point[2]-restored->anchor_z());}
            require(std::abs(bottom+10.)<1e-9 && std::abs(top-.2)<1e-9,"Centered cutter moved its entry plane");
            const double r=s.diameter*.5, R=s.recess_diameter*.5;
            double expected=pi*r*r*10.2;
            if (s.type==Type::Counterbore) expected=pi*(r*r*8.+R*R*2.2);
            if (s.type==Type::Nut) expected=pi*r*r*8.+2.*std::sqrt(3.)*R*R*2.2;
            if (s.type==Type::Countersink) {
                const double cone=recess_depth(s), upper=R+.2;
                expected=pi*r*r*(10.-cone)+pi*(cone+.2)*(r*r+r*upper+upper*upper)/3.;
            }
            require(std::abs(actual/expected-1.)<.001, "Cutter volume does not match its specified dimensions");
        }
    }
    for (int face=0;face<6;++face) {
        const auto b=basis(static_cast<Face>(face));
        const Point cross{{b.u[1]*b.v[2]-b.u[2]*b.v[1],b.u[2]*b.v[0]-b.u[0]*b.v[2],b.u[0]*b.v[1]-b.u[1]*b.v[0]}};
        require(cross==b.outward,"Face transform reverses winding");
    }
    Spec invalid;
    invalid.diameter=std::numeric_limits<double>::quiet_NaN();
    require(validate(invalid)==Error::Size,"NaN accepted");
    invalid=Spec{}; invalid.through=false; invalid.depth=-1.;
    require(validate(invalid)==Error::Depth,"Negative depth accepted");
    invalid=Spec{}; invalid.type=Type::Pilot;
    require(validate(invalid)==Error::Pilot,"Oversized pilot accepted");
    invalid=Spec{}; invalid.type=Type::Countersink; invalid.recess_diameter=6.; invalid.angle=180.;
    require(validate(invalid)==Error::Angle,"Invalid cone accepted");
    invalid.angle=90.;
    bool rejected=false;
    try { make_mesh(invalid,1.); } catch(const std::invalid_argument&) { rejected=true; }
    require(rejected,"Recess deeper than hole accepted");
    require(!decode("{}"),"Missing feature fields accepted");
    require(!decode(std::string(8193,'x')),"Oversized feature accepted");
    auto definition=nlohmann::json::parse(encode(Feature{}));
    definition["version"]=2; require(!decode(definition.dump()),"Unknown feature version accepted");
    definition["version"]=1; definition["type"]=99;require(!decode(definition.dump()),"Unknown hole type accepted");
    definition["type"]=0;definition["cut_depth"]=-1.;require(!decode(definition.dump()),"Invalid stored cutter depth accepted");
    std::cout<<"49 cutters: manifold/winding/volume, definition round-trip and fixed entry plane; 6 face transforms; invalid input/version checks passed\n";
}
