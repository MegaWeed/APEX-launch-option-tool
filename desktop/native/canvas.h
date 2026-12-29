#pragma once
#include "model.h"
#include <d2d1.h>
#include <dwrite.h>
#include <dwmapi.h>
#include <windowsx.h>
#include <commctrl.h>
#include <shellapi.h>
#include <functional>
#include <array>

namespace apex {
using Color = unsigned;
struct Palette {
    Color bg, paper, field, ink, muted, border, accent, tint, link, good, warn, bad;
};
constexpr Palette day{0xf3f5f8,0xffffff,0xf6f7fa,0x17202d,0x536174,0xd9dfe7,0xc72632,0xfff1f1,0x235caa,0x177444,0x915610,0xb72e25};
constexpr Palette night{0x11151c,0x1b212b,0x242d39,0xf0f3f8,0xaebacb,0x364151,0xff737a,0x38242c,0x93bfff,0x65d69b,0xffc172,0xff8d81};
struct Box {
    float x,y,w,h;
    float end() const {return x+w;}
    float bottom() const {return y+h;}
    D2D1_RECT_F rect() const {return {x,y,end(),bottom()};}
    bool hit(float a,float b) const {return x<=a && a<end() && y<=b && b<bottom();}
    Box intersect(Box other) const {
        auto l=std::max(x,other.x),t=std::max(y,other.y);
        return {l,t,std::min(end(),other.end())-l,std::min(bottom(),other.bottom())-t};
    }
    Box inset(float p) const {return {x+p,y+p,w-2*p,h-2*p};}
};
using winrt::com_ptr;
enum Type { Body, Strong, Code, CodeBold };
constexpr Color none=0xffffffff;
inline COLORREF rgb(Color c) {return RGB(c>>16,c>>8,c);}

struct Canvas {
    com_ptr<ID2D1Factory> factory;
    com_ptr<IDWriteFactory> write;
    com_ptr<ID2D1DCRenderTarget> rt;
    com_ptr<ID2D1SolidColorBrush> brush;
    std::map<std::pair<int,Type>,com_ptr<IDWriteTextFormat>> fonts;
    Canvas() {
        winrt::check_hresult(D2D1CreateFactory(D2D1_FACTORY_TYPE_SINGLE_THREADED,factory.put()));
        winrt::check_hresult(DWriteCreateFactory(DWRITE_FACTORY_TYPE_SHARED,__uuidof(IDWriteFactory),
            reinterpret_cast<IUnknown**>(write.put())));
    }
    void begin(HDC dc, RECT rc, float dpi) {
        if (!rt) {
            auto props=D2D1::RenderTargetProperties(D2D1_RENDER_TARGET_TYPE_DEFAULT,
                D2D1::PixelFormat(DXGI_FORMAT_B8G8R8A8_UNORM,D2D1_ALPHA_MODE_IGNORE));
            winrt::check_hresult(factory->CreateDCRenderTarget(&props,rt.put()));
            winrt::check_hresult(rt->CreateSolidColorBrush(D2D1::ColorF(0u),brush.put()));
        }
        rt->SetDpi(dpi,dpi);
        winrt::check_hresult(rt->BindDC(dc,&rc));
        rt->BeginDraw();
    }
    void finish() {
        if (FAILED(rt->EndDraw())) {brush=nullptr;rt=nullptr;}
    }
    ID2D1SolidColorBrush* paint(Color c,float alpha=1) {
        brush->SetColor(D2D1::ColorF(c,alpha));return brush.get();
    }
    void box(Box b,Color bg,Color edge=none,float radius=9,float alpha=1) {
        auto r=D2D1::RoundedRect(b.rect(),radius,radius);
        if (bg!=none) rt->FillRoundedRectangle(r,paint(bg,alpha));
        if (edge!=none) rt->DrawRoundedRectangle(r,paint(edge));
    }
    void line(float x,float y,float x2,float y2,Color color,float width=1) {
        rt->DrawLine({x,y},{x2,y2},paint(color),width);
    }
    com_ptr<IDWriteTextLayout> layout(const Str& s,float w,int size,Type type) {
        auto& font=fonts[{size,type}];
        if (!font) {
            winrt::check_hresult(write->CreateTextFormat(type>=Code?L"Consolas":L"Segoe UI",nullptr,
                type==Body||type==Code?DWRITE_FONT_WEIGHT_NORMAL:DWRITE_FONT_WEIGHT_SEMI_BOLD,
                DWRITE_FONT_STYLE_NORMAL,DWRITE_FONT_STRETCH_NORMAL,float(size),L"zh-CN",font.put()));
        }
        com_ptr<IDWriteTextLayout> l;
        winrt::check_hresult(write->CreateTextLayout(s.c_str(),UINT32(s.size()),font.get(),std::max(1.f,w),100000,l.put()));
        return l;
    }
    float width(const Str& s,int size,Type type=Body) {
        DWRITE_TEXT_METRICS m{};
        layout(s,10000,size,type)->GetMetrics(&m);
        return std::ceil(m.widthIncludingTrailingWhitespace);
    }
    float text(Box b,const Str& s,Color color,int size=14,Type type=Body,bool center=false) {
        if (s.empty() || b.w<=0) return 0;
        auto l=layout(s,b.w,size,type);
        DWRITE_TEXT_METRICS m{};
        if (b.h>0) {
            l->SetMaxHeight(b.h);
            l->SetWordWrapping(DWRITE_WORD_WRAPPING_NO_WRAP);
            l->SetParagraphAlignment(DWRITE_PARAGRAPH_ALIGNMENT_CENTER);
        }
        if (center) l->SetTextAlignment(DWRITE_TEXT_ALIGNMENT_CENTER);
        l->GetMetrics(&m);
        rt->DrawTextLayout({b.x,b.y},l.get(),paint(color),D2D1_DRAW_TEXT_OPTIONS_CLIP);
        return std::ceil(m.height);
    }
};
} // namespace apex
