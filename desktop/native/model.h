#pragma once
#include <windows.h>
#include <winrt/Windows.Foundation.Collections.h>
#include <winrt/Windows.Data.Json.h>
#include <algorithm>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <map>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

namespace apex {
using namespace winrt::Windows::Data::Json;
using Str = std::wstring;
using J = JsonObject;
namespace fs = std::filesystem;

inline Str lower(Str s) {
    if (!s.empty()) CharLowerBuffW(s.data(), static_cast<DWORD>(s.size()));
    return s;
}
inline Str trim(const Str& s) {
    auto a = s.find_first_not_of(L" \t\r\n");
    return a == Str::npos ? L"" : s.substr(a, s.find_last_not_of(L" \t\r\n") - a + 1);
}
inline Str replace(Str s, const Str& what, const Str& with) {
    for (size_t p = 0; (p = s.find(what,p)) != Str::npos; p += with.size())
        s.replace(p, what.size(), with);
    return s;
}
inline Str stringOf(const IJsonValue& v) {
    if (v.ValueType() == JsonValueType::Null) return {};
    return (v.ValueType() == JsonValueType::String ? v.GetString() : v.Stringify()).c_str();
}
inline Str get(const J& j, const Str& key) {
    return j && j.HasKey(key) ? stringOf(j.GetNamedValue(key)) : Str{};
}
inline J obj(const J& j, const Str& key) {
    return j.GetNamedObject(key, nullptr);
}
inline Str utf8(const std::string& bytes) { return winrt::to_hstring(bytes).c_str(); }
inline J catalog() {
    auto r = FindResourceW(nullptr, MAKEINTRESOURCEW(101), RT_RCDATA);
    auto p = static_cast<const char*>(LockResource(LoadResource(nullptr, r)));
    if (!p) throw std::runtime_error("Catalog resource missing");
    return J::Parse(winrt::to_hstring(std::string_view(p, SizeofResource(nullptr, r))));
}

struct Option {
    J data, value, risk;
    Str flag, kind, tier, category, exclusive, status, search;
    int group, rank;
    bool hidden() const { return tier == L"hidden"; }
    bool expert() const { return tier == L"expert"; }
    bool takesValue() const { return kind != L"none"; }
    explicit Option(J d) : data(d), value(obj(d,L"value")), risk(obj(d,L"risk")),
        flag(get(d,L"flag")), kind(get(value,L"kind")), tier(get(d,L"ui_tier")),
        category(get(d,L"category")), exclusive(get(d,L"exclusive_group")), status(get(d,L"status")),
        group(int(d.GetNamedNumber(L"group"))), rank(int(d.GetNamedNumber(L"popular_rank",0))) {
        search = flag;
        for (auto key : {L"name_zh", L"name_en", L"description_zh", L"description_en"}) search += L" " + get(d,key);
        for (auto alias : d.GetNamedArray(L"aliases")) search += L" " + stringOf(alias);
        search = lower(search);
    }
    Str normalize(Str v) const {
        if (!value.GetNamedBoolean(L"quote",false)) return trim(v);
        Str out;
        for (auto c : v) {
            if (wcschr(L"\"'“”‘’",c)) continue;
            if (iswspace(c) || c == L',' || c == L'，') {
                if (!out.empty() && out.back() != ' ') out += ' ';
            } else out += c;
        }
        return trim(out);
    }
};

inline bool decimal(const Str& v, bool integer) {
    size_t i = v.starts_with(L"-") ? 1 : 0;
    if (i == v.size() || !iswdigit(v[i])) return false;
    while (i < v.size() && iswdigit(v[i])) ++i;
    if (i == v.size()) return true;
    if (integer || v[i++] != L'.' || i == v.size()) return false;
    return v.find_first_not_of(L"0123456789",i) == Str::npos;
}
inline bool isFlag(const Str& s) {
    return s.size() > 1 && (s[0]=='-' || s[0]=='+') && (iswalpha(s[1]) || s[1]=='_');
}
inline std::vector<Str> tokenize(const Str& line) {
    std::vector<Str> tokens;
    for (size_t i=0;i<line.size();) {
        if (iswspace(line[i])) { ++i; continue; }
        if (wcschr(L"\"“”",line[i])) {
            auto end = line.find_first_of(L"\"“”",i+1);
            if (end != Str::npos) {
                tokens.push_back(line.substr(i+1,end-i-1));
                i=end+1;
                continue;
            }
        }
        size_t start=i;
        while (i<line.size() && !iswspace(line[i])) ++i;
        tokens.push_back(line.substr(start,i-start));
    }
    return tokens;
}

struct Report {
    int id;
    Str kind, flag, value;
    int priority() const { return kind == L"dead" ? 0 : kind == L"ok" ? 2 : 1; }
};

struct Model {
    J data = catalog(), strings = obj(data,L"strings");
    bool zh = PRIMARYLANGID(GetUserDefaultUILanguage()) == LANG_CHINESE;
    bool expert=false, reference=false, onlySelected=false;
    std::vector<Option> opts;
    std::map<Str,int> byFlag;
    std::map<Str,J> categories, sources;
    std::map<int,Str> selected;
    std::vector<Report> reports;
    bool imported=false;
    Str steamStatus;
    int replaced=-1, replacement=-1;

    Model() {
        for (auto item : data.GetNamedArray(L"categories")) categories.emplace(get(item.GetObject(),L"id"),item.GetObject());
        for (auto item : data.GetNamedArray(L"sources")) sources.emplace(get(item.GetObject(),L"id"),item.GetObject());
        for (auto item : data.GetNamedArray(L"options")) {
            auto& o = opts.emplace_back(item.GetObject());
            int id = int(opts.size())-1;
            byFlag[lower(o.flag)] = id;
            for (auto alias : o.data.GetNamedArray(L"aliases")) byFlag.emplace(lower(stringOf(alias)),id);
        }
    }
    J lang() const { return obj(strings,zh?L"zh":L"en"); }
    Str t(const Str& key) const { return get(lang(),key); }
    Str local(const J& j, const Str& key) const {
        if (!zh && j.HasKey(key+L"_en")) return get(j,key+L"_en");
        return get(j,key+L"_zh");
    }
    Str range(const J& v, const Str& label) const {
        auto max=get(v,L"max");
        return replace(replace(t(label),L"{min}",get(v,L"min")),L"{max}",max.empty()?L"∞":max);
    }
    Str error(const Option& o, const Str& raw) const {
        if (!o.takesValue()) return {};
        const auto& v=o.value;
        Str s=o.normalize(raw);
        if (s.empty()) return t(o.kind==L"string"?L"needText":L"needValue");
        if (o.kind==L"int" || o.kind==L"number") {
            auto sp=obj(v,L"special");
            if (sp && sp.HasKey(s)) return {};
            if (!decimal(s,o.kind==L"int")) return t(L"notNumber");
            auto n=wcstod(s.c_str(),nullptr);
            if (!std::isfinite(n)) return t(L"notNumber");
            if ((!get(v,L"min").empty() && n<v.GetNamedNumber(L"min")) ||
                (!get(v,L"max").empty() && n>v.GetNamedNumber(L"max"))) return range(v,L"outOfRange");
        }
        if (v.HasKey(L"pattern")) {
            auto parts=tokenize(s);
            if (parts.size()!=3 || !std::all_of(parts.begin(),parts.end(),[](auto& a){return decimal(a,true);})) return t(L"badFormat");
        }
        if (o.kind==L"enum") {
            for (auto c : v.GetNamedArray(L"choices")) if (get(c.GetObject(),L"value")==s) return {};
            return t(L"needValue");
        }
        return {};
    }
    void select(int id, Str value) {
        const auto& o=opts[id];
        if (o.hidden()) return;
        replaced=-1;
        if (!o.exclusive.empty()) {
            for (auto it=selected.begin();it!=selected.end();) {
                if (it->first!=id && opts[it->first].exclusive==o.exclusive) {
                    replaced=it->first; replacement=id;
                    it=selected.erase(it);
                } else ++it;
            }
        }
        if (o.expert()) expert=true;
        selected[id]=o.takesValue()?value:L"";
    }
    Str output() const {
        Str line;
        for (auto prefix : {L'-',L'+'}) for (auto& [id,raw] : selected) {
            auto& o=opts[id];
            if (o.flag[0]!=prefix || !error(o,raw).empty()) continue;
            if (!line.empty()) line+=' ';
            line+=o.flag;
            if (!o.takesValue()) continue;
            Str v=o.normalize(raw);
            if (o.value.GetNamedBoolean(L"quote",false) || v.find_first_of(L" \r\n\t")!=Str::npos) {
                std::erase(v,L'"');
                v=L"\""+v+L"\"";
            }
            line+=L" "+v;
        }
        return line;
    }

    void readLine(const Str& text) {
        steamStatus.clear();
        imported=!trim(text).empty();
        reports.clear();
        auto tokens=tokenize(text);
        for (size_t i=0;i<tokens.size();++i) {
            if (!isFlag(tokens[i])) continue;
            auto split=tokens[i].find('=');
            Str flag=tokens[i].substr(0,split);
            Str val=split==Str::npos?L"":tokens[i].substr(split+1);
            auto it=byFlag.find(lower(flag));
            if (it==byFlag.end() && flag.front()=='+') {
                Str base=flag;
                while (iswdigit(base.back())) base.pop_back();
                it=byFlag.find(lower(base));
            }
            int id=it==byFlag.end()?-1:it->second;
            if (split==Str::npos && (id<0 || opts[id].takesValue()) && i+1<tokens.size() && !isFlag(tokens[i+1])) {
                val=tokens[++i];
                if (id>=0 && opts[id].value.HasKey(L"pattern")) {
                    Str joined=val;
                    for (auto j=i+1;j<tokens.size() && j<=i+2 && !isFlag(tokens[j]) && !error(opts[id],joined).empty();++j) {
                        joined+=L" "+tokens[j];
                        if (error(opts[id],joined).empty()) { val=opts[id].normalize(joined);i=j;break; }
                    }
                }
            }
            if (id<0) { reports.push_back({id,L"unknown",flag,val});continue; }
            auto& o=opts[id];
            Str kind;
            if (o.category==L"security" || get(o.risk,L"level")==L"high") kind=L"danger";
            else if (o.category==L"not_apex") kind=L"notapex";
            else if (o.status==L"no_effect" || o.status==L"removed") kind=L"dead";
            else if (o.hidden()) kind=L"hidden";
            else {
                select(id,val);
                kind=error(o,val).empty()?L"ok":L"badvalue";
            }
            reports.push_back({id,kind,o.flag,val});
        }
        replaced=-1;
        std::stable_sort(reports.begin(),reports.end(),[](auto& a,auto& b){return a.priority()<b.priority();});
    }

    using Groups = std::map<int,std::vector<int>>;
    Groups groups(const Str& query) const {
        Groups groups;
        std::wistringstream words(lower(query));
        std::vector<Str> search;
        for (Str word;words>>word;) search.push_back(word);
        for (int i=0;i<int(opts.size());++i) {
            auto& o=opts[i];
            if ((o.hidden() && !reference) || (o.expert() && !expert) || (onlySelected && !selected.contains(i))) continue;
            if (std::all_of(search.begin(),search.end(),[&](auto& word){return o.search.find(word)!=Str::npos;}))
                groups[o.group].push_back(i);
        }
        if (groups.contains(0))
            std::stable_sort(groups[0].begin(),groups[0].end(),[&](int a,int b){return opts[a].rank<opts[b].rank;});
        return groups;
    }
    using Choices=std::vector<std::pair<Str,Str>>;
    Choices choices(const Option& o) const {
        Choices out;
        const auto& v=o.value;
        auto add=[&](Str value,Str label={}) {
            if (value.empty() || !error(o,value).empty()) return;
            for (auto& item:out) if (item.first==value) return;
            out.emplace_back(value,label.empty()?value:label);
        };
        if (o.kind==L"enum") {
            for (auto c : v.GetNamedArray(L"choices")) {
                auto j=c.GetObject();
                Str x=get(j,L"value");
                Str label=local(j,L"label");
                add(x,label.starts_with(x)?label:x+L" · "+label);
            }
        } else {
            if (v.HasKey(L"presets")) for (auto p : v.GetNamedArray(L"presets")) {
                auto j=p.GetObject();
                Str x=get(j,L"value"), label=local(j,L"label");
                add(x,label.starts_with(x)?label:label+L" · "+x);
            }
            if (v.HasKey(L"examples")) for (auto e : v.GetNamedArray(L"examples")) add(stringOf(e));
            add(get(v,L"default"));add(get(v,L"suggest"));
            if (auto sp=obj(v,L"special")) for (auto item:sp) add(item.Key().c_str());
        }
        return out;
    }

    bool dark=false;
    void load(const fs::path& path) {
        std::ifstream f(path,std::ios::binary);
        if (!f) return;
        try {
            std::string bytes{std::istreambuf_iterator<char>(f),{}};
            J state=J::Parse(winrt::to_hstring(bytes));
            zh=state.GetNamedBoolean(L"zh",zh);
            dark=state.GetNamedBoolean(L"dark",dark);
            expert=state.GetNamedBoolean(L"expert",false);
            if (auto entries=obj(state,L"selected")) for (auto e:entries) {
                auto it=byFlag.find(lower(e.Key().c_str()));
                if (it!=byFlag.end() && e.Value().ValueType()==JsonValueType::String)
                    select(it->second,stringOf(e.Value()));
            }
            replaced=-1;
        } catch (const winrt::hresult_error&) { selected.clear(); }
    }
    bool save(const fs::path& path) const {
        J state, entries;
        for (auto& [id,value]:selected) entries.Insert(opts[id].flag,JsonValue::CreateStringValue(value));
        state.Insert(L"selected",entries);
        state.Insert(L"zh",JsonValue::CreateBooleanValue(zh));
        state.Insert(L"dark",JsonValue::CreateBooleanValue(dark));
        state.Insert(L"expert",JsonValue::CreateBooleanValue(expert));
        std::error_code ec;
        fs::create_directories(path.parent_path(),ec);
        if (ec) return false;
        auto temp=path;
        temp+=L"."+std::to_wstring(GetCurrentProcessId())+L".tmp";
        std::ofstream file(temp,std::ios::binary);
        file<<winrt::to_string(state.Stringify());
        file.close();
        if (file && MoveFileExW(temp.c_str(),path.c_str(),MOVEFILE_REPLACE_EXISTING|MOVEFILE_WRITE_THROUGH)) return true;
        fs::remove(temp,ec);
        return false;
    }
};
} // namespace apex
