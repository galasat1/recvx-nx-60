"""va_lsfg_cv.py : ghep LSFG + Status Monitor vao ~/cv_lsfg/src (chay lai duoc)."""
import os,shutil,subprocess
S=os.path.expanduser('~/cv_lsfg/src/'); H=os.path.dirname(os.path.abspath(__file__)); K=os.path.expanduser('~/sho_nx/proj/nx/')
subprocess.check_call(['git','checkout','--','pc/CMakeLists.txt','pc/src/gs/gs_gl.c','pc/src/host/render.c','pc/src/host/host.c'],cwd=S)
D=S+'pc/switch/lsfg/'; os.makedirs(D,exist_ok=True)
shutil.copy(H+'/lsfg_cv.c',D)
for f in ('cf_overlay.cpp','switch_saltynx.cpp'): shutil.copy(K+f,D)
shutil.copytree(K+'rex',D+'rex',dirs_exist_ok=True)
open(D+'lsfg_cv.h','w').write('#pragma once\nint cv_lsfg_on(void);\nint cv_lsfg_present(int ww, int wh, int moi);\nint cv_lsfg_reshow(int ww, int wh);\n')
def va(p,ds):
    t=open(S+p,encoding='utf-8').read()
    for a,b in ds: assert t.count(a)==1,(p,a[:60],t.count(a)); t=t.replace(a,b)
    open(S+p,'w',encoding='utf-8').write(t); print('OK',p)
va('pc/CMakeLists.txt',[('    nx_generate_nacp(OUTPUT','''    # LSFG (Me 21/12/2026)
    set(LSFG_SWITCH_DEKO3D OFF CACHE BOOL "" FORCE)
    set(LSFG_SWITCH_VULKAN OFF CACHE BOOL "" FORCE)
    set(LSFG_SWITCH_GL ON CACHE BOOL "" FORCE)
    add_subdirectory("/mnt/c/port/tools/lsfg/lsfg_switch" lsfg_switch)
    add_library(cvlsfg STATIC switch/lsfg/lsfg_cv.c switch/lsfg/cf_overlay.cpp switch/lsfg/switch_saltynx.cpp)
    target_include_directories(cvlsfg PRIVATE switch/lsfg src/render)
    target_compile_definitions(cvlsfg PRIVATE LSFG_SWITCH_GL=1)
    target_compile_features(cvlsfg PRIVATE cxx_std_20)
    target_link_libraries(cvlsfg PUBLIC lsfg_switch)
    target_link_libraries(recvx PRIVATE cvlsfg EGL glapi drm_nouveau)
    target_link_options(recvx PRIVATE -Wl,--wrap=nwindowQueueBuffer)
    nx_generate_nacp(OUTPUT''')])
va('pc/src/gs/gs_gl.c',[('#include <SDL3/SDL.h>\n#include <stdio.h>','#include "../../switch/lsfg/lsfg_cv.h"\n#include <SDL3/SDL.h>\n#include <stdio.h>'),
('''    } else {
        draw_display(final_vw ? img[fin].tex : 0,''','''    } else if (!g_config.interpolate && lsfg_seen == frame_no && cv_lsfg_reshow(ww, wh)) {   /* LSFG: the kept real image */
    } else {
        draw_display(final_vw ? img[fin].tex : 0,'''),
('''    if (hdr && ww > 0 && wh > 0) {   /* the overlay on its own''','''    if (!hdr && !g_config.interpolate) { cv_lsfg_present(ww, wh, lsfg_seen != frame_no); lsfg_seen = frame_no; }
    if (hdr && ww > 0 && wh > 0) {   /* the overlay on its own'''),
('''    int inbetween = cur && snapshot_valid && t < 1.0f, hdr''','''    static uint64_t lsfg_seen = UINT64_MAX;
    int inbetween = cur && snapshot_valid && t < 1.0f, hdr''')])
va('pc/src/host/render.c',[('''        f = stream_pop(!cur ?''','''        /* LSFG: generated image, then the frame itself, then nothing until the next frame */
        if (cur && !frame_start && !g_config.interpolate && cv_lsfg_on() && (shown == 1 || shown >= 2)) f = shown == 1 ? NULL : stream_pop(50);
        else
        f = stream_pop(!cur ?'''),
('''                if (g_config.vsync && swap_avg''','''                if (g_config.vsync && !g_config.interpolate && cv_lsfg_on()) pace_until = 0;   /* LSFG: the swap queue paces */
                else if (g_config.vsync && swap_avg'''),
('void render_loop(void)\n','#include "../../switch/lsfg/lsfg_cv.h"\nvoid render_loop(void)\n')])
# bang do rong chu cua ban Viet hoa (NRO cua Van khac ban phat hanh v1.1-nx dung 1 cho nay: 0xaac900)
import re
p=S+'decomp/src/ps2/veronica/prog/message.c'; m=open(p,encoding='utf-8').read()
m,n=re.subn(r'(FontSz\[126\] = \{)[^}]*\}',r'\1 0x04, 0x03, 0x06, 0x1c, 0x1c, 0x09, 0x1c, 0x03, 0x05, 0x05, 0x1c, 0x07, 0x04, 0x08, 0x03, 0x07, 0x08, 0x07, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x03, 0x04, 0x1c, 0x1c, 0x1c, 0x08, 0x1c, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x05, 0x08, 0x08, 0x08, 0x09, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x09, 0x08, 0x08, 0x09, 0x08, 0x09, 0x08, 0x0e, 0x1c, 0x0e, 0x1c, 0x08, 0x04, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x05, 0x07, 0x08, 0x05, 0x09, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x09, 0x08, 0x08, 0x08, 0x1c, 0x1c, 0x1c, 0x09, 0x1c, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c }',m); assert n==1; open(p,'w',encoding='utf-8').write(m); print('OK FontSz')
