#include "canvas.h"
#include "steam.h"

namespace apex {
constexpr wchar_t className[]=L"ApexLaunchHelper.Native";
enum Field { Search, Output, Import, Value, Fov, FieldCount };
enum Region { Cards, Side, Params, Notes, RegionCount };
struct Scroll {
    Box viewport{}, thumb{};
    float offset=0, max=0;
    void set(float y) {offset=std::clamp(y,0.f,max);}
};
using Action=std::function<void()>;
struct Hot { Box area; Action run; };
inline Str readText(HWND h) {
    Str s(size_t(GetWindowTextLengthW(h))+1,L'\0');
    s.resize(GetWindowTextW(h,s.data(),int(s.size())));
    return s;
}

struct Window : Canvas, Model {
    HWND hwnd=nullptr;
    HWND edits[FieldCount]{};
    HFONT font=nullptr, mono=nullptr;
    HBRUSH fieldBrush=nullptr;
    float dpi=96, scale=1, w=0,h=0, mx=-1,my=-1;
    Palette p=day;
    fs::path file;
    Groups listing;
    Str outputLine, draft, fovInput, validation, copyStatus;
    bool writing=false, dirty=false, sideOnly=false, saveFailed=false, tracking=false;
    Box clip{}, modal{}, focusRect{};
    int current=-1, keyboard=-1, drag=-1;
    float dragPoint=0;
    Scroll scroll[RegionCount];
    std::vector<Hot> targets;
    Hot down{};
    Choices presets;
    bool editing=false, overlay=false;
    bool shown[FieldCount]{};
    RECT previous[FieldCount]{}, clips[FieldCount]{};

    explicit Window(HWND window):hwnd(window) {
        wchar_t exe[32768]{};
        GetModuleFileNameW(nullptr,exe,32768);
        file=fs::path(exe).parent_path()/L".storage"/L"native.json";
        DWORD light=1, bytes=sizeof(light);
        RegGetValueW(HKEY_CURRENT_USER,L"Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize",
            L"AppsUseLightTheme",RRF_RT_REG_DWORD,nullptr,&light,&bytes);
        dark=!light;
        load(file);
        for (int i=0;i<FieldCount;++i) {
            DWORD style=WS_CHILD|WS_TABSTOP|ES_NOHIDESEL;
            if (i==Import || i==Output) style|=ES_MULTILINE|ES_AUTOVSCROLL|ES_WANTRETURN;
            else style|=ES_AUTOHSCROLL;
            if (i==Output) style|=ES_READONLY;
            edits[i]=CreateWindowExW(0,L"EDIT",L"",style,0,0,1,1,hwnd,HMENU(INT_PTR(100+i)),nullptr,nullptr);
            if (!edits[i]) winrt::throw_last_error();
            SendMessageW(edits[i],EM_SETLIMITTEXT,65535,0);
            SendMessageW(edits[i],EM_SETMARGINS,EC_LEFTMARGIN|EC_RIGHTMARGIN,0);
        }
        theme();
        setDpi(GetDpiForWindow(hwnd));
        refresh(false);
    }
    ~Window() {DeleteObject(font);DeleteObject(mono);DeleteObject(fieldBrush);}
    void invalidate() {InvalidateRect(hwnd,nullptr,FALSE);}
    void theme() {
        p=dark?night:day;
        BOOL enabled=dark;
        DwmSetWindowAttribute(hwnd,20,&enabled,sizeof(enabled));
        DeleteObject(fieldBrush);
        fieldBrush=CreateSolidBrush(rgb(p.field));
        for (auto edit:edits) InvalidateRect(edit,nullptr,TRUE);
    }
    void setDpi(UINT n) {
        dpi=float(n);scale=dpi/96;
        auto make=[&](const wchar_t* family,int size){
            return CreateFontW(-int(std::round(size*scale)),0,0,0,FW_NORMAL,FALSE,FALSE,FALSE,DEFAULT_CHARSET,
                OUT_DEFAULT_PRECIS,CLIP_DEFAULT_PRECIS,CLEARTYPE_QUALITY,DEFAULT_PITCH,family);
        };
        auto old=font, oldMono=mono;
        font=make(L"Segoe UI",15);mono=make(L"Consolas",15);
        for (int i=0;i<FieldCount;++i) SendMessageW(edits[i],WM_SETFONT,WPARAM(i==Search?font:mono),TRUE);
        DeleteObject(old);DeleteObject(oldMono);
    }
    void setText(Field f,const Str& value) {
        writing=true;
        SetWindowTextW(edits[f],value.c_str());
        writing=false;
    }
    void refresh(bool persist=true) {
        listing=groups(readText(edits[Search]));
        outputLine=output();
        setText(Output,outputLine);
        SetWindowTextW(hwnd,t(L"appTitle").c_str());
        if (persist) saveFailed=!save(file);
        keyboard=-1;copyStatus.clear();invalidate();
    }
    void refilter() {
        listing=groups(readText(edits[Search]));
        scroll[Cards].offset=0;
        keyboard=-1;invalidate();
    }
    void copy() {
        if (outputLine.empty()) return;
        bool ok=false;
        if (OpenClipboard(hwnd)) {
            auto n=(outputLine.size()+1)*sizeof(wchar_t);
            auto memory=GlobalAlloc(GMEM_MOVEABLE,n);
            if (auto ptr=GlobalLock(memory)) {
                memcpy(ptr,outputLine.c_str(),n);
                GlobalUnlock(memory);
                ok=EmptyClipboard() && SetClipboardData(CF_UNICODETEXT,memory);
            }
            if (!ok && memory) GlobalFree(memory);
            CloseClipboard();
        }
        copyStatus=ok?L"copied":L"copyFail";
        SetTimer(hwnd,1,1800,nullptr);invalidate();
    }
    void commitImport() {
        if (!dirty) return;
        dirty=false;
        readLine(readText(edits[Import]));
        refresh(imported);
    }
    void fromSteam() {
        auto result=readSteam(get(data,L"app"));
        if (result.status==L"steamLoaded") {
            setText(Import,result.text);dirty=false;
            readLine(result.text);refresh();
        }
        steamStatus=result.status;
        invalidate();
    }
    void dismiss() {
        current=-1;keyboard=-1;
        SetFocus(hwnd);invalidate();
    }
    void open(int id,bool info=false) {
        const auto& o=opts[id];
        if (!info && !o.hidden() && !o.takesValue()) {
            if (selected.erase(id)) replaced=-1;
            else select(id,L"");
            refresh();return;
        }
        current=id;keyboard=-1;showDetails=false;
        editing=!o.hidden() && o.takesValue();
        validation.clear();fovInput.clear();draft.clear();presets.clear();
        scroll[Params].offset=scroll[Notes].offset=0;
        if (editing) {
            draft=selected.contains(id)?selected.at(id):get(o.value,L"suggest");
            if (!selected.contains(id) && draft.empty()) draft=get(o.value,L"default");
            presets=choices(o);
            setText(Value,draft);setText(Fov,L"");
        }
        invalidate();UpdateWindow(hwnd);
        if (editing && o.kind!=L"enum") {
            ShowWindow(edits[Value],SW_SHOWNA);SetFocus(edits[Value]);
            SendMessageW(edits[Value],EM_SETSEL,0,-1);
        } else SetFocus(hwnd);
    }
    void submit() {
        if (current<0) return;
        if (!editing) {dismiss();return;}
        const auto& o=opts[current];
        validation=error(o,draft);
        if (!validation.empty()) {invalidate();return;}
        select(current,o.normalize(draft));dismiss();refresh();
    }
    void fill(const Str& value) {
        draft=value;validation.clear();setText(Value,draft);
        if (opts[current].kind!=L"enum") SetFocus(edits[Value]);
        invalidate();
    }
    void convert() {
        auto formula=obj(opts[current].value,L"fov_formula");
        if (!formula || !decimal(trim(fovInput),false)) {validation=t(L"notNumber");invalidate();return;}
        double f=wcstod(fovInput.c_str(),nullptr);
        double x=(formula.GetNamedNumber(L"a")*f+formula.GetNamedNumber(L"b"))/formula.GetNamedNumber(L"c");
        if (!std::isfinite(x*1e5)) {validation=t(L"notNumber");invalidate();return;}
        auto s=std::to_wstring(std::round(x*1e5)/1e5);
        if (s.find('.')!=Str::npos) {
            while (s.back()=='0') s.pop_back();
            if (s.back()=='.') s.pop_back();
        }
        fill(s);validation=error(opts[current],draft);
    }

    bool active() const {return (current>=0)==overlay;}
    bool hover(Box b) const {return active() && clip.hit(mx,my) && b.hit(mx,my);}
    void hot(Box b,Action fn) {
        if (!active()) return;
        b=b.intersect(clip);
        if (b.w<=0 || b.h<=0) return;
        if (int(targets.size())==keyboard) focusRect=b;
        targets.push_back({b,std::move(fn)});
    }
    void button(Box b,const Str& caption,Action fn,bool red=false,bool marked=false,Color ink=none) {
        bool over=hover(b);
        Color fillColor=red?(over?0xb01829:0xcc2835):marked?p.tint:over?p.field:p.paper;
        box(b,fillColor,red?none:marked||over?p.accent:p.border,7);
        text(b.inset(2),caption,red?0xffffff:marked?p.accent:ink!=none?ink:p.ink,14,Strong,true);
        hot(b,std::move(fn));
    }
    void field(Field f,Box b,const Str& placeholder) {
        bool focused=GetFocus()==edits[f];
        box(b,p.field,focused?p.link:f==Value&&!validation.empty()?p.bad:p.border,8);
        Box inner=b.inset(10);
        if (f!=Output && f!=Import) {inner.h=22;inner.y=b.y+(b.h-22)/2;}
        Box visible=inner.intersect(clip);
        if (!active() || visible.h<1 || visible.w<1) {
            if (!active()) text(inner,readText(edits[f]),p.muted,14,f==Search?Body:Code);
            return;
        }
        // Native EDIT handles IME, text selection, undo and clipboard operations.
        auto px=[&](float n){return LONG(std::round(n*scale));};
        RECT pos{px(inner.x),px(inner.y),px(inner.end()),px(inner.bottom())};
        RECT crop{0,px(visible.y)-pos.top,pos.right-pos.left,px(visible.bottom())-pos.top};
        HWND e=edits[f];
        bool empty=GetWindowTextLengthW(e)==0 && !focused;
        if (empty) {
            text(inner,placeholder,p.muted,14,Body);
            hot(b,[this,f]{ShowWindow(edits[f],SW_SHOWNA);SetFocus(edits[f]);invalidate();});
        } else {
            shown[f]=true;
            if (!EqualRect(&pos,&previous[f])) {
                previous[f]=pos;
                SetWindowPos(e,nullptr,pos.left,pos.top,pos.right-pos.left,pos.bottom-pos.top,SWP_NOZORDER|SWP_NOACTIVATE);
            }
            if (!EqualRect(&crop,&clips[f])) {
                clips[f]=crop;SetWindowRgn(e,CreateRectRgnIndirect(&crop),TRUE);
            }
            if (f==Output || f==Import) {
                auto lines=SendMessageW(e,EM_GETLINECOUNT,0,0);
                bool bar=(GetWindowLongW(e,GWL_STYLE)&WS_VSCROLL)!=0;
                bool overflow=lines*18>inner.h;
                if (bar!=overflow) ShowScrollBar(e,SB_VERT,overflow);
            }
            if (!IsWindowVisible(e)) ShowWindow(e,SW_SHOWNA);
            hot(b,[this,f]{SetFocus(edits[f]);});
        }
    }
    void beginScroll(Region id,Box b) {
        auto& sc=scroll[id];
        if (active()) sc.viewport=b;
        clip=b;
        rt->PushAxisAlignedClip(b.rect(),D2D1_ANTIALIAS_MODE_ALIASED);
    }
    void endScroll(Region id,float bottom) {
        rt->PopAxisAlignedClip();
        Box b=clip;clip={0,0,w,h};
        auto& sc=scroll[id];
        if (!active()) return;
        sc.max=std::max(0.f,bottom+sc.offset-b.bottom());
        if (sc.offset>sc.max+0.01f) {sc.offset=sc.max;invalidate();}
        sc.thumb={};
        if (sc.max<1) return;
        float length=std::max(32.f,b.h*b.h/(sc.max+b.h));
        float top=b.y+(b.h-length)*sc.offset/sc.max;
        sc.thumb={b.end()-12,top,12,length};
        bool over=hover(sc.thumb) || int(id)==drag;
        box({b.end()-(over?9.f:7.f),top,over?7.f:5.f,length},over?p.muted:dark?0x475367:0xbfc9d6,none,3);
    }

    float paragraph(float x,float y,float width,const Str& s,Color color,int size=14,Type type=Body) {
        return text({x,y,width,0},s,color,size,type);
    }
    void tick(float x,float y,Color color) {
        line(x,y,x+4,y+4,color,2);line(x+4,y+4,x+12,y-5,color,2);
    }
    void drawCards(Box area) {
        float x=area.x,y=area.y;
        float width=area.w-15;
        field(Search,{x,y,width,42},t(L"search"));
        y+=53;
        float cx=x;
        auto filter=[&](Str label,bool& checked,bool persist){
            float span=this->width(label,13)+31;
            if (cx>x && cx+span>x+width) {cx=x;y+=30;}
            Box b{cx,y,span,25};
            box({cx+1,y+5,15,15},checked?0xcc2835:p.paper,checked?none:hover(b)?p.accent:p.border,4);
            if (checked) tick(cx+2,y+13,0xffffff);
            text({cx+23,y,span-20,25},label,p.ink,13);
            hot(b,[this,&checked,persist]{checked=!checked;refilter();if(persist)saveFailed=!save(file);});
            cx+=span+14;
        };
        filter(t(L"showExpert"),expert,true);filter(t(L"onlySelected"),onlySelected,false);filter(t(L"showReference"),reference,false);
        y+=36;
        beginScroll(Cards,{x-2,y,area.w+2,area.bottom()-y});
        y-=scroll[Cards].offset;
        int cols=width>=970?3:width>=590?2:1;
        float col=(width-10*(cols-1))/cols;
        bool banner=false;
        if (listing.empty()) y+=paragraph(x,y+20,width,t(L"noMatch"),p.muted)+30;
        for (auto& [group,ids]:listing) {
            const auto& first=opts[ids[0]];
            if (first.hidden() && !banner) {
                banner=true;
                y+=paragraph(x,y+9,width,t(L"referenceBanner"),p.warn)+20;
            }
            if (y+42>clip.y) {
                auto label=local(categories.at(group==0?L"popular":first.category),L"name");
                line(x+2,y+27,x+6,y+11,first.hidden()?p.warn:p.accent,4);
                float tw=std::min(width-58,this->width(label,16,Strong)+3);
                text({x+15,y,tw,38},label,p.ink,16,Strong);
                text({x+tw+20,y,35,38},std::to_wstring(ids.size()),p.muted,13,Code);
                if (tw+61<width) line(x+tw+54,y+20,x+width,y+20,p.border);
            }
            y+=42;
            for (size_t i=0;i<ids.size();++i) {
                int id=ids[i];
                auto& o=opts[id];
                int k=int(i)%cols;
                Box b{x+k*(col+10),y,col,79};
                if (b.bottom()>=clip.y && y<clip.bottom()) {
                    bool on=selected.contains(id), over=hover(b);
                    box(b,on?p.tint:o.hidden()?p.field:p.paper,on||over?p.accent:p.border,9);
                    bool info=!o.takesValue()&&!o.hidden();
                    float available=col-28-(on?20:0)-(info?23:0);
                    int size=this->width(o.flag,15,CodeBold)>available?13:15;
                    auto lines=this->width(o.flag,size,CodeBold)>available?2:1;
                    auto flagLayout=layout(o.flag,available,size,CodeBold);
                    flagLayout->SetWordWrapping(DWRITE_WORD_WRAPPING_CHARACTER);
                    flagLayout->SetMaxHeight(lines*18.f);
                    rt->DrawTextLayout({b.x+14,y+10},flagLayout.get(),paint(on?p.accent:p.ink),D2D1_DRAW_TEXT_OPTIONS_CLIP);
                    Str desc=local(o.data,L"description");
                    size_t end=desc.find(zh?L"。":L". ");
                    if (end!=Str::npos) desc.resize(end+1);
                    float dy=lines==1?34.f:50.f;
                    auto summary=layout(desc,col-28,13,Body);
                    summary->SetMaxHeight(lines==1?37.f:20.f);
                    rt->DrawTextLayout({b.x+14,y+dy},summary.get(),paint(p.muted),D2D1_DRAW_TEXT_OPTIONS_CLIP);
                    if (on) tick(b.end()-27,y+20,p.accent);
                    hot(b,[this,id]{open(id);});
                    if (info) {
                        Box ib{b.end()-(on?57.f:35.f),y+6,28,28};
                        if (over||keyboard==int(targets.size())||keyboard==int(targets.size())-1) {
                            box(ib.inset(6),none,p.muted,8);
                            text(ib,L"i",p.muted,12,Strong,true);
                        }
                        hot(ib,[this,id]{open(id,true);});
                    }
                }
                if (k==cols-1 || i+1==ids.size()) y+=89;
            }
            y+=6;
        }
        Str meta=replace(replace(replace(replace(t(L"footerData"),L"{build}",get(data,L"build")),
            L"{date}",get(data,L"date")),L"{n}",std::to_wstring(opts.size())),L"{s}",std::to_wstring(sources.size()));
        y+=paragraph(x,y+6,width,meta,p.muted,12)+28;
        endScroll(Cards,y);
    }

    void drawSide(Box area) {
        beginScroll(Side,area);
        float x=area.x+19,y=area.y+1-scroll[Side].offset,width=area.w-51;
        float panelX=x-18;
        auto panel=[&](float top,float height) {box({panelX,top,width+36,height},p.paper,p.border,12);};
        panel(y,232);
        text({x,y+14,width-90,28},t(L"outputTitle"),p.ink,17,Strong);
        text({x+width-90,y+15,93,26},replace(t(L"selectedCount"),L"{n}",std::to_wstring(selected.size())),p.muted,13,Body,true);
        field(Output,{x,y+52,width,106},t(L"outputEmpty"));
        button({x,y+173,width-104,40},t(copyStatus==L"copied"?L"copied":L"copy"),[this]{copy();},true);
        button({x+width-92,y+173,92,40},t(L"clear"),[this]{
            selected.clear();reports.clear();steamStatus.clear();imported=dirty=false;
            replaced=-1;setText(Import,L"");refresh();
        });
        y+=244;
        auto notice=[&](Str s,Color c){y+=paragraph(x,y,width,s,c,13)+9;};
        if (saveFailed) notice(zh?L"设置无法保存，请检查目录写入权限。":L"Cannot save settings in this folder.",p.bad);
        if (copyStatus==L"copyFail") notice(t(copyStatus),p.bad);
        if (replaced>=0) notice(replace(replace(t(L"exclusiveSwapped"),L"{old}",opts[replaced].flag),L"{new}",opts[replacement].flag),p.link);
        bool warned=false;
        for (auto& [id,v]:selected) {
            auto& o=opts[id];
            auto msg=error(o,v);
            if (!msg.empty()) notice(o.flag+L" · "+msg,p.bad);
            if (o.expert() && !warned) {notice(t(L"expertWarn"),p.warn);warned=true;}
            if (get(o.risk,L"level")!=L"low") notice(o.flag+L" · "+local(o.risk,L"note"),p.warn);
        }
        float sw=this->width(t(L"steamRead"),14,Strong)+26;
        bool stacked=this->width(t(L"importTitle"),17,Strong)+sw+8>width;
        float jump=stacked?39.f:0.f;
        panel(y,219+jump);
        text({x,y+13,width,32},t(L"importTitle"),p.ink,17,Strong);
        button({stacked?x:x+width-sw,y+14+jump,sw,32},t(L"steamRead"),[this]{fromSteam();},false,false,p.link);
        y+=jump;
        paragraph(x,y+56,width,t(L"importHint"),p.muted,13);
        field(Import,{x,y+111,width,90},t(L"importPlaceholder"));
        y+=234;
        if (!steamStatus.empty()) notice(t(steamStatus),steamStatus==L"steamLoaded"?p.good:p.warn);
        if (imported) {
            y+=paragraph(x,y,width,t(L"importReport"),p.ink,16,Strong)+10;
            if (reports.empty()) notice(t(L"imp_nothing"),p.muted);
            for (auto& r:reports) {
                auto color=r.kind==L"ok"?p.good:r.kind==L"danger"?p.bad:p.warn;
                Str flag=r.flag+(r.value.empty()?L"":L" "+r.value);
                notice(flag+L"  —  "+t(L"imp_"+r.kind),color);
                if (r.id>=0 && r.kind!=L"ok") {
                    auto& o=opts[r.id];
                    Str reason=r.kind==L"badvalue"?error(o,r.value):local(o.risk,L"note");
                    if (reason.empty()) reason=local(o.data,L"notes");
                    if (!reason.empty()) notice(reason,p.muted);
                }
            }
            y+=6;
        }
        y+=paragraph(x,y,width,t(L"howTitle"),p.ink,15,Strong)+12;
        int n=1;
        for (auto s:lang().GetNamedArray(L"howSteps")) {
            text({x,y,18,19},std::to_wstring(n++),p.accent,13,CodeBold);
            y+=paragraph(x+24,y,width-24,stringOf(s),p.muted,13)+7;
        }
        y+=10;
        notice(t(L"safety"),p.good);
        endScroll(Side,y+12);
    }

    void optionInfo(float x,float& y,float width,const Option& o) {
        auto add=[&](Str s,Color c,int size=14,Type type=Body){
            if (!s.empty()) y+=paragraph(x,y,width,s,c,size,type)+10;
        };
        add(o.flag,p.ink,21,CodeBold);
        Str name=local(o.data,L"name");
        if (name!=o.flag) add(name,p.muted,15,Strong);
        Str label=get(obj(lang(),L"status"),o.status);
        if (o.expert()) label+=L" · "+get(obj(lang(),L"tier"),L"expert");
        auto level=get(o.risk,L"level");
        if (level!=L"low") label+=L" · "+get(obj(lang(),L"risk"),level);
        add(label,level!=L"low"||o.status==L"disputed"?p.warn:o.status==L"official"?p.good:p.link,13,Strong);
        add(local(o.data,L"description"),p.ink);
        if (o.expert()) add(t(L"expertWarn"),p.warn,13);
        add(local(o.risk,L"note"),p.warn,13);
    }
    void editor(Box b,const Option& o) {
        beginScroll(Params,b);
        float x=b.x+24,y=b.y+23-scroll[Params].offset,width=b.w-53;
        optionInfo(x,y,width,o);
        auto& v=o.value;
        if (o.kind!=L"enum") {
            y+=8;
            field(Value,{x,y,width,43},replace(t(L"valueFor"),L"{flag}",o.flag));
            y+=50;
            Str hint;
            if (!get(v,L"min").empty()) hint=range(v,L"range");
            if (!get(v,L"default").empty()) {
                if (!hint.empty()) hint+=L"  ·  ";
                hint+=replace(t(L"defaultIs"),L"{v}",get(v,L"default"));
            }
            if (v.HasKey(L"unit")) hint+=L"  "+get(v,L"unit");
            if (!hint.empty()) y+=paragraph(x,y,width,hint,p.muted,13)+8;
        }
        if (!validation.empty()) y+=paragraph(x,y,width,validation,p.bad,13)+8;
        if (!presets.empty()) {
            y+=paragraph(x,y+5,width,t(L"presets"),p.ink,14,Strong)+15;
            float cx=x;
            for (auto& [value,label]:presets) {
                float span=std::min(width,std::max(54.f,this->width(label,14,Strong)+24));
                if (cx>x && cx+span>x+width) {cx=x;y+=41;}
                button({cx,y,span,33},label,[this,value=value]{fill(value);},false,draft==value);
                cx+=span+7;
            }
            y+=46;
        }
        if (auto formula=obj(v,L"fov_formula")) {
            text({x,y,108,39},t(L"fovCalc"),p.ink,13,Strong);
            field(Fov,{x+110,y,88,40},L"120");
            button({x+208,y,76,40},t(L"fovApply"),[this]{convert();});
            y+=51;
            if (decimal(draft,false) && error(o,draft).empty()) {
                double value=(formula.GetNamedNumber(L"c")*wcstod(draft.c_str(),nullptr)-formula.GetNamedNumber(L"b"))/formula.GetNamedNumber(L"a");
                wchar_t val[64]{};
                swprintf_s(val,L"%.1f",value);
                y+=paragraph(x,y,width,replace(t(L"fovNow"),L"{v}",val),p.link,13)+8;
            }
        }
        if (auto sp=obj(v,zh?L"special":L"special_en")) for (auto item:sp)
            y+=paragraph(x,y,width,Str(item.Key())+L"  —  "+stringOf(item.Value()),p.muted,13)+6;
        endScroll(Params,y+18);
    }
    void details(Box b,const Option& o) {
        beginScroll(Notes,b);
        float x=b.x+24,y=b.y+23-scroll[Notes].offset,width=b.w-54;
        if (!editing) optionInfo(x,y,width,o);
        line(x+1,y+18,x+5,y+2,p.accent,4);
        y+=paragraph(x+16,y,width-16,t(L"details"),p.ink,17,Strong)+15;
        auto notes=local(o.data,L"notes");
        size_t start=0;
        for (size_t i=0;i<notes.size();++i) {
            bool boundary=notes[i]==L'。' || (notes[i]=='.' && i+1<notes.size() && notes[i+1]==' ');
            if ((boundary && i-start>=(zh?48:114)) || i+1==notes.size()) {
                y+=paragraph(x,y,width,trim(notes.substr(start,i-start+1)),p.ink)+11;
                start=i+1;
            }
        }
        bool found=o.data.GetNamedBoolean(L"found_in_steam_binary",false);
        y+=paragraph(x,y,width,(found?L"✓  ":L"×  ")+t(found?L"foundInBinary":L"notInBinary"),p.muted,13)+22;
        box({b.x,y,b.w,std::max(b.bottom()-y,0.f)},p.field,none,0);
        line(b.x,y,b.end(),y,p.border);
        y+=17;
        auto refs=o.data.GetNamedArray(L"sources");
        y+=paragraph(x,y,width,t(L"sources")+L"  "+std::to_wstring(refs.Size()),p.ink,16,Strong)+15;
        int n=1;
        for (auto r:refs) {
            const auto& s=sources.at(stringOf(r));
            auto url=get(s,L"url");
            bool link=url.starts_with(L"https://") || url.starts_with(L"http://");
            text({x,y,24,19},std::to_wstring(n++)+L".",p.muted,13,Code);
            float sh=paragraph(x+26,y,width-26,get(s,L"title"),link?p.link:p.ink,14,Strong);
            if (link) hot({x+25,y,width-25,sh},[this,url]{ShellExecuteW(hwnd,L"open",url.c_str(),nullptr,nullptr,SW_SHOWNORMAL);});
            y+=sh+5;
            y+=paragraph(x+26,y,width-26,get(s,L"publisher")+L"  ·  "+get(s,L"date"),p.muted,12)+12;
            line(x+26,y,x+width,y,p.border);
            y+=12;
        }
        endScroll(Notes,y+8);
    }
    bool showDetails=false;
    void dialog() {
        overlay=true;
        box({0,0,w,h},0x0b111d,none,0,.52f);
        const auto& o=opts[current];
        bool split=editing && w>=800;
        float width=std::min(w-40,split?1240.f:680.f);
        float height=std::min(h-36,split?std::clamp(h*.7f,540.f,760.f):780.f);
        modal={(w-width)/2,(h-height)/2,width,height};
        box(modal,p.paper,p.border,14);
        float left=split?std::min(width*.52f,550.f):width;
        bool tabs=editing && !split;
        float top=modal.y+(tabs?60.f:4.f);
        if (tabs) {
            button({modal.x+16,modal.y+13,120,35},zh?L"参数设置":L"Settings",[this]{showDetails=false;invalidate();},false,!showDetails);
            button({modal.x+144,modal.y+13,120,35},t(L"details"),[this]{showDetails=true;invalidate();},false,showDetails);
        }
        if (editing && (split || !showDetails)) editor({modal.x+1,top,left-2,modal.bottom()-top-73},o);
        if (split) {
            line(modal.x+left,modal.y,modal.x+left,modal.bottom(),p.border);
            details({modal.x+left+1,top,width-left-3,modal.bottom()-top-9},o);
        } else if (!editing || showDetails) details({modal.x+1,top,width-3,modal.bottom()-top-73},o);
        float bottom=modal.bottom()-72;
        line(modal.x,bottom,modal.x+left,bottom,p.border);
        float right=modal.x+left-18;
        auto action=[&](Str label,Action fn,bool primary){
            float span=std::max(74.f,this->width(label,14,Strong)+25);
            right-=span;
            button({right,bottom+15,span,40},label,fn,primary);
            right-=9;
        };
        if (editing) action(t(selected.contains(current)?L"saveOption":L"addOption"),[this]{showDetails=false;submit();},true);
        action(t(editing?L"cancel":L"close"),[this]{dismiss();},false);
        if (editing && selected.contains(current)) {
            auto label=t(L"removeOption");
            button({modal.x+16,bottom+15,std::min(right-modal.x-20,this->width(label,14,Strong)+22),40},
                label,[this]{selected.erase(current);replaced=-1;dismiss();refresh();},false,false,p.bad);
        }
    }
    void draw(HDC dc) {
        RECT rc{};GetClientRect(hwnd,&rc);
        if (!rc.right || !rc.bottom || IsIconic(hwnd)) return;
        w=rc.right/scale;h=rc.bottom/scale;
        begin(dc,rc,dpi);
        rt->Clear(D2D1::ColorF(p.bg));
        targets.clear();overlay=false;focusRect={};
        std::fill_n(shown,FieldCount,false);
        for (auto& sc:scroll) {sc.viewport={};sc.thumb={};}
        clip={0,0,w,h};
        bool narrow=w<920;
        float page=std::min(1540.f,w-44),x=(w-page)/2;
        box({0,0,w,76},p.paper,none,0);
        line(0,76,w,76,p.border);
        line(x+2,50,x+15,23,0xcc2835,6);
        line(x+15,23,x+28,50,0xcc2835,6);
        line(x+11,45,x+19,45,0xcc2835,4);
        float right=x+page;
        button({right-64,20,64,36},t(L"langBtn"),[this]{zh=!zh;refresh();});
        button({right-114,20,40,36},dark?L"☀":L"☾",[this]{dark=!dark;theme();refresh();});
        float room=page-175;
        text({x+44,0,room,76},t(L"appTitle"),p.ink,w<640?17:21,Strong);
        if (!narrow) {
            float sep=x+65+width(t(L"appTitle"),21,Strong);
            line(sep,28,sep,48,p.border);
            text({sep+18,0,220,76},L"APEX LEGENDS   /   STEAM",p.muted,13,CodeBold);
        }
        float y=narrow?145.f:98.f;
        if (narrow) {
            button({x,89,144,40},zh?L"启动项列表":L"Options",[this]{sideOnly=false;invalidate();},false,!sideOnly);
            button({x+153,89,191,40},(zh?L"生成与导入":L"Output & import")+Str(L"  ·  ")+std::to_wstring(selected.size()),
                [this]{sideOnly=true;invalidate();},false,sideOnly);
        }
        float sidebar=narrow?page:std::clamp(page*.33f,382.f,435.f);
        if (!narrow || !sideOnly) drawCards({x,y,narrow?page:page-sidebar-10,h-y-13});
        if (!narrow || sideOnly) drawSide({right-sidebar,y,sidebar,h-y-13});
        if (current>=0) dialog();
        if (focusRect.w>2) box(focusRect.inset(2),none,p.link,6);
        finish();
        for (int i=0;i<FieldCount;++i) if (!shown[i] && IsWindowVisible(edits[i])) ShowWindow(edits[i],SW_HIDE);
    }

    Hot hit() {
        for (auto it=targets.rbegin();it!=targets.rend();++it) if (it->area.hit(mx,my)) return *it;
        return {};
    }
    void mouseDown() {
        auto target=hit();
        SetFocus(hwnd);
        SetCapture(hwnd);
        keyboard=-1;
        down={};
        for (int i=0;i<RegionCount;++i) if (scroll[i].thumb.hit(mx,my)) {
            drag=i;dragPoint=my-scroll[i].thumb.y;return;
        }
        if (current>=0 && !modal.hit(mx,my)) {
            down={{0,0,w,h},[this]{if (!modal.hit(mx,my)) dismiss();}};
        } else down=std::move(target);
        invalidate();
    }
    void move() {
        if (!tracking) {
            TRACKMOUSEEVENT track{sizeof(track),TME_LEAVE,hwnd,0};
            TrackMouseEvent(&track);tracking=true;
        }
        if (drag>=0) {
            auto& sc=scroll[drag];
            sc.set((my-dragPoint-sc.viewport.y)*sc.max/std::max(1.f,sc.viewport.h-sc.thumb.h));
        }
        SetCursor(LoadCursorW(nullptr,hit().run?IDC_HAND:IDC_ARROW));
        invalidate();
    }
    bool key(WPARAM code) {
        HWND focused=GetFocus();
        if (code==VK_ESCAPE && current>=0) {dismiss();return true;}
        if (code=='A' && GetKeyState(VK_CONTROL)<0 && focused!=hwnd) {
            SendMessageW(focused,EM_SETSEL,0,-1);return true;
        }
        if (code==VK_TAB && !targets.empty()) {
            int delta=GetKeyState(VK_SHIFT)<0?-1:1;
            int index=keyboard;
            if (focused!=hwnd) {
                RECT r{};GetWindowRect(focused,&r);
                POINT pos{(r.left+r.right)/2,(r.top+r.bottom)/2};ScreenToClient(hwnd,&pos);
                for (int i=0;i<int(targets.size());++i)
                    if (targets[i].area.hit(pos.x/scale,pos.y/scale)) {index=i;break;}
            }
            SetFocus(hwnd);
            int count=int(targets.size());
            keyboard=(index+delta+count)%count;
            invalidate();return true;
        }
        if ((code==VK_RETURN || code==VK_SPACE) && focused==hwnd && keyboard>=0 && keyboard<int(targets.size())) {
            auto fn=targets[keyboard].run;fn();return true;
        }
        if (code==VK_RETURN && current>=0) {
            if (focused==edits[Fov]) convert();
            else {showDetails=false;submit();}
            return true;
        }
        if (focused==hwnd && (code==VK_NEXT || code==VK_PRIOR || code==VK_DOWN || code==VK_UP)) {
            auto& sc=scroll[current>=0 && scroll[Notes].viewport.h>0?Notes:scroll[Cards].viewport.h>0?Cards:Side];
            float moveBy=code==VK_NEXT||code==VK_PRIOR?sc.viewport.h*.8f:45.f;
            sc.set(sc.offset+(code==VK_NEXT||code==VK_DOWN?moveBy:-moveBy));
            keyboard=-1;invalidate();return true;
        }
        return false;
    }
    LRESULT handle(UINT msg,WPARAM wp,LPARAM lp) {
        if (msg==WM_MOUSEMOVE || msg==WM_LBUTTONUP || msg==WM_LBUTTONDOWN) {
            mx=GET_X_LPARAM(lp)/scale;my=GET_Y_LPARAM(lp)/scale;
        }
        switch (msg) {
        case WM_MOUSEMOVE: move();return 0;
        case WM_MOUSELEAVE:tracking=false;mx=my=-1;invalidate();return 0;
        case WM_LBUTTONDOWN: mouseDown();return 0;
        case WM_LBUTTONUP: {
            auto pressed=std::move(down);down={};
            ReleaseCapture();
            if (pressed.run && pressed.area.hit(mx,my)) pressed.run();
            return 0;
        }
        case WM_CAPTURECHANGED: drag=-1;down={};invalidate();return 0;
        case WM_MOUSEWHEEL: {
            POINT at{GET_X_LPARAM(lp),GET_Y_LPARAM(lp)};
            ScreenToClient(hwnd,&at);
            for (auto& sc:scroll) if (sc.viewport.hit(at.x/scale,at.y/scale)) {
                sc.set(sc.offset-float(GET_WHEEL_DELTA_WPARAM(wp))*.72f);keyboard=-1;invalidate();break;
            }
            return 0;
        }
        case WM_COMMAND: {
            int i=LOWORD(wp)-100,ev=HIWORD(wp);
            if (i<0 || i>=FieldCount || writing) break;
            if (ev==EN_CHANGE) {
                if (i==Search) refilter();
                if (i==Import) {dirty=true;steamStatus.clear();}
                if (i==Value && current>=0) {draft=readText(edits[Value]);validation=error(opts[current],draft);}
                if (i==Fov) fovInput=readText(edits[Fov]);
            }
            if (ev==EN_KILLFOCUS && i==Import) commitImport();
            if (ev==EN_SETFOCUS) keyboard=-1;
            if (ev==EN_CHANGE || ev==EN_KILLFOCUS || ev==EN_SETFOCUS) invalidate();
            return 0;
        }
        case WM_CTLCOLORSTATIC: case WM_CTLCOLOREDIT:
            SetTextColor(HDC(wp),rgb(p.ink));SetBkColor(HDC(wp),rgb(p.field));return LRESULT(fieldBrush);
        case WM_TIMER: KillTimer(hwnd,1);copyStatus.clear();invalidate();return 0;
        case WM_DPICHANGED: {
            setDpi(HIWORD(wp));auto r=reinterpret_cast<RECT*>(lp);
            SetWindowPos(hwnd,nullptr,r->left,r->top,r->right-r->left,r->bottom-r->top,SWP_NOZORDER|SWP_NOACTIVATE);
            invalidate();return 0;
        }
        case WM_GETMINMAXINFO: {
            auto m=reinterpret_cast<MINMAXINFO*>(lp);
            m->ptMinTrackSize={LONG(480*scale),LONG(540*scale)};return 0;
        }
        case WM_SIZE: invalidate();return 0;
        case WM_ERASEBKGND: return 1;
        case WM_PAINT: {
            PAINTSTRUCT ps{};
            HDC dc=BeginPaint(hwnd,&ps);
            draw(dc);EndPaint(hwnd,&ps);return 0;
        }
        case WM_PRINTCLIENT: draw(HDC(wp));return 0;
        case WM_DESTROY: PostQuitMessage(0);return 0;
        }
        return DefWindowProcW(hwnd,msg,wp,lp);
    }
};

static Window* app=nullptr;
static LRESULT CALLBACK windowProc(HWND hwnd,UINT msg,WPARAM wp,LPARAM lp) {
    if (!app) return DefWindowProcW(hwnd,msg,wp,lp);
    return app->handle(msg,wp,lp);
}
} // namespace apex

int WINAPI wWinMain(HINSTANCE instance,HINSTANCE,PWSTR,int mode) try {
    using namespace apex;
    SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
    winrt::init_apartment(winrt::apartment_type::single_threaded);
    WNDCLASSW cls{};
    cls.lpfnWndProc=windowProc;cls.hInstance=instance;cls.lpszClassName=className;
    cls.hCursor=LoadCursorW(nullptr,IDC_ARROW);
    cls.hIcon=LoadIconW(instance,MAKEINTRESOURCEW(1));
    if (!RegisterClassW(&cls)) winrt::throw_last_error();
    auto dpi=GetDpiForSystem();
    RECT area{}; SystemParametersInfoW(SPI_GETWORKAREA,0,&area,0);
    int width=std::min<int>(MulDiv(1320,dpi,96),area.right-area.left);
    int height=std::min<int>(MulDiv(900,dpi,96),area.bottom-area.top);
    HWND hwnd=CreateWindowExW(0,className,L"Apex",WS_OVERLAPPEDWINDOW|WS_CLIPCHILDREN,
        (area.left+area.right-width)/2,(area.top+area.bottom-height)/2,width,height,nullptr,nullptr,instance,nullptr);
    if (!hwnd) winrt::throw_last_error();
    Window window(hwnd);app=&window;
    ShowWindow(hwnd,mode);UpdateWindow(hwnd);
    MSG msg{};
    while (GetMessageW(&msg,nullptr,0,0)>0) {
        if (msg.message==WM_KEYDOWN && window.key(msg.wParam)) continue;
        TranslateMessage(&msg);DispatchMessageW(&msg);
    }
    app=nullptr;
    return 0;
} catch (const winrt::hresult_error& e) {
    MessageBoxW(nullptr,e.message().c_str(),L"Apex Launch Options Helper",MB_ICONERROR);
    return 1;
} catch (const std::exception& e) {
    MessageBoxA(nullptr,e.what(),"Apex Launch Options Helper",MB_ICONERROR);
    return 1;
}
