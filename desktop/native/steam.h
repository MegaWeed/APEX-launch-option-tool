#pragma once
#include "model.h"

namespace apex {
struct SteamResult { Str status, text; };

// Steam's KeyValues format allows quoted keys, escaped quotes, comments and nested blocks.
inline SteamResult parseSteam(std::wstring_view text, const Str& appId) {
    const std::vector<Str> path{L"userlocalconfigstore",L"software",L"valve",L"steam",L"apps",appId};
    std::vector<Str> stack;
    std::optional<Str> key;
    Str options;
    bool inApp=false;
    const SteamResult invalid{L"steamFailed",{}};
    if (text.find_first_not_of(L" \r\n\t\ufeff")==std::wstring_view::npos) return invalid;
    for (size_t pos=0;pos<text.size();) {
        wchar_t c=text[pos++];
        if (iswspace(c) || c==0xfeff) continue;
        if (c=='/' && pos<text.size() && text[pos]=='/') {
            pos=text.find_first_of(L"\r\n",pos);
            continue;
        }
        if (c=='{') {
            if (!key) return invalid;
            stack.push_back(*key);
            key.reset();
            if (stack==path) inApp=true;
        } else if (c=='}') {
            if (key || stack.empty()) return invalid;
            if (inApp && stack.size()==path.size()) return {trim(options).empty()?L"steamEmpty":L"steamLoaded",options};
            stack.pop_back();
        } else {
            Str token;
            if (c=='"') {
                while (pos<text.size() && text[pos]!='"') {
                    if (text[pos]=='\\' && pos+1<text.size() && (text[pos+1]=='"' || text[pos+1]=='\\')) ++pos;
                    token+=text[pos++];
                }
                if (pos==text.size()) return invalid;
                ++pos;
            } else {
                token+=c;
                while (pos<text.size() && !iswspace(text[pos]) && text[pos]!='{' && text[pos]!='}') token+=text[pos++];
            }
            if (!key) key=lower(token);
            else {
                if (inApp && stack.size()==path.size() && *key==L"launchoptions") options=token;
                key.reset();
            }
        }
    }
    return !stack.empty() || key ? invalid : SteamResult{L"steamNoApex",{}};
}

inline SteamResult readSteam(const Str& appId) {
    wchar_t root[32768]{};
    DWORD bytes=sizeof(root);
    if (RegGetValueW(HKEY_CURRENT_USER,L"Software\\Valve\\Steam",L"SteamPath",RRF_RT_REG_SZ,nullptr,root,&bytes)!=ERROR_SUCCESS)
        return {L"steamNotFound",{}};
    if (!iswalpha(root[0]) || root[1]!=':' || (root[2]!='/' && root[2]!='\\'))
        return {L"steamNotFound",{}};
    DWORD id=0;
    bytes=sizeof(id);
    if (RegGetValueW(HKEY_CURRENT_USER,L"Software\\Valve\\Steam\\ActiveProcess",L"ActiveUser",RRF_RT_REG_DWORD,nullptr,&id,&bytes)!=ERROR_SUCCESS || !id)
        return {L"steamNoUser",{}};
    auto path=fs::path(root)/L"userdata"/std::to_wstring(id)/L"config"/L"localconfig.vdf";
    std::ifstream input(path,std::ios::binary);
    if (!input) return {L"steamFailed",{}};
    std::string bytesIn{std::istreambuf_iterator<char>(input),{}};
    try {
        return parseSteam(utf8(bytesIn),appId);
    } catch (const winrt::hresult_error&) {
        return {L"steamFailed",{}};
    }
}
} // namespace apex
