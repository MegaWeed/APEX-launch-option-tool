#include "steam.h"
#include <cassert>
#include <iostream>

using namespace apex;
int main() try {
    std::cout<<std::unitbuf;
    winrt::init_apartment(winrt::apartment_type::single_threaded);
    Model m;
    int presets=0, switches=0, editors=0, refs=0;
    for (auto& o:m.opts) {
        assert(m.categories.contains(o.category));
        for (auto ref:o.data.GetNamedArray(L"sources")) assert(m.sources.contains(stringOf(ref)));
        if (o.hidden()) ++refs;
        else if (!o.takesValue()) ++switches;
        else {
            ++editors;
            auto choices=m.choices(o);
            if (o.kind==L"enum") assert(choices.size()==o.value.GetNamedArray(L"choices").Size());
            if (o.kind!=L"enum") presets+=int(choices.size());
            for (auto& [v,label]:choices) assert(!label.empty() && m.error(o,v).empty());
        }
    }
    std::cout<<m.opts.size()<<" options, "<<switches<<" switches, "<<editors<<" editors, "<<refs<<" references, "<<presets<<" presets\n";
    m.readLine(L"+fps_max 60 -fullscreen -windowed -insecure");
    assert(m.output()==L"-windowed +fps_max 60" && m.reports.front().kind==L"danger");
    m.readLine(L"-refresh 144 -sw +fps_max=165 +reticle_color 255 0 0");
    assert(m.output()==L"-windowed +fps_max 165 +reticle_color \"255 0 0\"" && m.reports.front().kind==L"dead");
    m.readLine(L"+reticle_color “-5，2，500” +fps_max -1");
    assert(m.output()==L"-windowed +fps_max -1 +reticle_color \"-5 2 500\"");
    m.readLine(L"+fps_max 1010 +cl_showfps 3");
    assert(m.reports.front().kind==L"badvalue" && m.output().find(L"fps_max")==Str::npos);
    assert(!m.error(m.opts[m.byFlag.at(L"+cl_fovscale")],Str(500,L'9')).empty());
    assert(m.groups(L"fps_max").at(0).front()==m.byFlag.at(L"+fps_max"));
    m.expert=m.reference=true;
    size_t total=0;
    for (auto& [key,group]:m.groups(L"")) total+=group.size();
    assert(total==m.opts.size());
    Str id=get(m.data,L"app");
    auto result=parseSteam(LR"(UserLocalConfigStore { Software { Valve { Steam { apps {
      99 { LaunchOptions "-nosound" } 1172470 { child { LaunchOptions "-high" }
      "LaunchOptions" "+fps_max 60 +reticle_color \"255 0 0\"" } } } } } })",id);
    assert(result.status==L"steamLoaded" && result.text==L"+fps_max 60 +reticle_color \"255 0 0\"");
    assert(parseSteam(L"UserLocalConfigStore {Software {Valve {Steam { apps {1172470 {}}}}}}",id).status==L"steamEmpty");
    assert(parseSteam(L"root {",id).status==L"steamFailed");
    assert(parseSteam(L"  \n",id).status==L"steamFailed");
    assert(parseSteam(L"UserLocalConfigStore { unrelated {1172470 {LaunchOptions \"-novid\"}}}",id).status==L"steamNoApex");
    auto file=fs::path(L".tmp/native")/(L"test-state-"+std::to_wstring(GetCurrentProcessId())+L".json");
    m.zh=false;
    assert(m.save(file));
    Model restored;
    restored.load(file);
    assert(!restored.zh && restored.selected==m.selected && restored.expert);
    fs::remove(file);
    std::cout<<"Native checks passed\n";
} catch (const winrt::hresult_error& e) {
    std::cerr<<std::hex<<e.code().value<<" "<<winrt::to_string(e.message())<<"\n";
    return 1;
} catch (const std::exception& e) {
    std::cerr<<e.what()<<"\n";
    return 1;
}
