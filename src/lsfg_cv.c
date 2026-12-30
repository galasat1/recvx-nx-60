/* LSFG cho recvx (Me 21/12/2026): lsfg_switch nhanh OpenGL. gs_present goi:
 *   cv_lsfg_present(ww, wh, moi): anh that vua ve xong tren FB 0 (moi = khung game moi). Tra 1 neu FB 0 da doi thanh khung sinh.
 *   cv_lsfg_reshow(ww, wh): lan hien sau cua cung khung: tra anh that da luu len FB 0 (khoi ve lai hau ky). 0 = chua co.
 * Cau hinh: sdmc:/switch/recvx/lsfg.ini, khong co thi sdmc:/config/lsfg/lsfg.ini. Log: /switch/recvx/recvx-lsfg.log */
#include <stdarg.h>
#include <stdio.h>
#include <stdint.h>
#include <time.h>
#include "gl_loader.h"
#include "lsfg_switch.h"
#include "lsfg_cv.h"

extern void* eglGetProcAddress(const char*);
extern void cf_overlay_beat(uint32_t w, uint32_t h);
static uint64_t extra;
uint64_t lsw_extra_presented(void) { return __atomic_load_n(&extra, __ATOMIC_RELAXED); }

static void (*p_get)(GLenum, GLint*);
static void (*p_geti)(GLenum, GLuint, GLint*);
static void (*p_get64i)(GLenum, GLuint, int64_t*);
static void (*p_sampler)(GLuint, GLuint);
static void (*p_storage)(GLenum, GLsizei, GLenum, GLsizei, GLsizei);
static void (*p_blit)(GLint, GLint, GLint, GLint, GLint, GLint, GLint, GLint, GLbitfield, GLenum);
static void (*p_ubase)(GLenum, GLuint, GLuint);
static void (*p_urange)(GLenum, GLuint, GLuint, GLintptr, GLsizeiptr);
static void (*p_usebuf)(GLenum, GLuint);
static GLenum (*p_err)(void);
static const GLubyte* (*p_str)(GLenum);
static void (*p_bindfb)(GLenum, GLuint);
static void (*p_fbtex)(GLenum, GLenum, GLenum, GLuint, GLint);
static void (*p_genfb)(GLsizei, GLuint*);
static void (*p_gentex)(GLsizei, GLuint*);
static void (*p_deltex)(GLsizei, const GLuint*);
static void (*p_bindtex)(GLenum, GLuint);
static void (*p_active)(GLenum);
static void (*p_prog)(GLuint);
static void (*p_dis)(GLenum);

#include <switch.h>
/* moc nop anh cho bo tinh nhip (lsfg_switch/src/nhip.cpp) */
Result __real_nwindowQueueBuffer(NWindow* a, s32 b, const NvMultiFence* c);
Result __wrap_nwindowQueueBuffer(NWindow* a, s32 b, const NvMultiFence* c)
{
    Result r = __real_nwindowQueueBuffer(a, b, c);
    if (R_SUCCEEDED(r)) lsw_nhip_nop(c);
    return r;
}
static FILE* lg;
static void say(const char* fmt, ...)
{
    va_list ap;
    if (!lg) lg = fopen("sdmc:/switch/recvx/recvx-lsfg.log", "w");
    if (!lg) return;
    va_start(ap, fmt); vfprintf(lg, fmt, ap); va_end(ap);
    fputc('\n', lg); fflush(lg);
}
static void lsw_say(int level, const char* msg) { say("[lsfg %d] %s", level, msg); }
static double now_s(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }

static LswGl* g;
static int state;   /* 0 chua thu, 1 chay, -1 tat */
static GLuint fb_a, fb_b, real_tex;
static int rw, rh, have_real;
static uint64_t n_real, n_gen, n_skip, n_show;
static double t0;

int cv_lsfg_on(void) { return state == 1; }

static int load(void)
{
#define L(v, n) if (!(*(void**)&v = eglGetProcAddress(n))) return 0;
    L(p_get, "glGetIntegerv") L(p_geti, "glGetIntegeri_v") L(p_get64i, "glGetInteger64i_v") L(p_sampler, "glBindSampler")
    L(p_storage, "glTexStorage2D") L(p_blit, "glBlitFramebuffer") L(p_ubase, "glBindBufferBase") L(p_urange, "glBindBufferRange")
    L(p_usebuf, "glBindBuffer") L(p_err, "glGetError") L(p_str, "glGetString") L(p_bindfb, "glBindFramebuffer")
    L(p_fbtex, "glFramebufferTexture2D") L(p_genfb, "glGenFramebuffers") L(p_gentex, "glGenTextures") L(p_deltex, "glDeleteTextures")
    L(p_bindtex, "glBindTexture") L(p_active, "glActiveTexture") L(p_prog, "glUseProgram") L(p_dis, "glDisable")
    return 1;
}

/* trang thai GL ma lsw_gl_run dung toi (renderer cua port nho san, khong dat lai moi khung) */
#define NU 16
#define NB 8
static struct { GLint tex[NU], smp[NU], unit, prog, ubo[NB]; int64_t off[NB], size[NB]; GLint ub; } sv;
static void save(void)
{
    p_get(0x84E0 /* ACTIVE_TEXTURE */, &sv.unit); p_get(0x8B8D /* CURRENT_PROGRAM */, &sv.prog); p_get(0x8A28, &sv.ub);
    for (int i = 0; i < NU; i++) {
        p_active(GL_TEXTURE0 + i);
        p_get(0x8069 /* TEXTURE_BINDING_2D */, &sv.tex[i]); p_get(0x8919 /* SAMPLER_BINDING */, &sv.smp[i]);
    }
    for (int i = 0; i < NB; i++) {
        p_geti(0x8A28 /* UNIFORM_BUFFER_BINDING */, i, &sv.ubo[i]);
        p_get64i(0x8A29, i, &sv.off[i]); p_get64i(0x8A2A, i, &sv.size[i]);
    }
}
static void restore(void)
{
    for (int i = 0; i < NU; i++) { p_active(GL_TEXTURE0 + i); p_bindtex(GL_TEXTURE_2D, sv.tex[i]); p_sampler(i, sv.smp[i]); }
    for (int i = 0; i < NB; i++) {
        if (sv.ubo[i] && sv.size[i] > 0) p_urange(GL_UNIFORM_BUFFER, i, sv.ubo[i], sv.off[i], sv.size[i]);
        else p_ubase(GL_UNIFORM_BUFFER, i, sv.ubo[i]);
    }
    p_usebuf(GL_UNIFORM_BUFFER, sv.ub); p_prog(sv.prog); p_active(sv.unit);
}

static void start(int ww, int wh)
{
    char err[256] = "";
    double a = now_s();
    if (!load()) { state = -1; say("LSFG TAT: thieu ham GL"); return; }
    lsw_set_log(lsw_say);
    lsw_set_port_folder("sdmc:/switch/recvx");
    if (lsw_load_config("sdmc:/switch/recvx/lsfg.ini") != 0) lsw_load_config(NULL);
    say("GL %s, cua so %dx%d", p_str(0x1F02), ww, wh);
    lsw_set_docked(wh > 720);
    save();
    g = lsw_gl_create(ww, wh, err, sizeof err);
    restore();
    while (p_err()) {}
    state = g ? 1 : -1;
    if (g) say("bo tinh nhip: %d", lsw_nhip_bat());
    {   /* Me 24/12/2026: homebrew mac dinh GPU 307 MHz; 0x92220008 = CPU 1020 / GPU 460 / MEM 1331, muc cam tay chinh thuc (khong phai OC) */
        FILE* f460 = fopen("sdmc:/switch/recvx/gpu460.txt", "r");
        if (f460) { fclose(f460); u32 cu = 0; apmGetPerformanceConfiguration(ApmPerformanceMode_Normal, &cu);
            say("xung cam tay: truoc 0x%x, dat 0x92220008 -> 0x%x", cu, apmSetPerformanceConfiguration(ApmPerformanceMode_Normal, 0x92220008)); }
        else say("xung cam tay: giu mac dinh");
    }
    if (g) say("LSFG BAT %ux%u (%.1f s)", lsw_gl_width(g), lsw_gl_height(g), now_s() - a);
    else say("LSFG TAT (%.1f s) %s", now_s() - a, err);
    p_genfb(1, &fb_a); p_genfb(1, &fb_b);
    t0 = now_s();
}

static void report(void)
{
    double t = now_s();
    if (t - t0 < 10) return;
    say("[lsfg-dem] %.1f s: khung that %llu (%.1f fps), LSFG hien %llu, bo qua %llu -> hien thi %.1f fps | so lan swap %.1f/s, GL loi 0x%x",
        t - t0, (unsigned long long)n_real, n_real / (t - t0), (unsigned long long)n_gen, (unsigned long long)n_skip,
        (n_real + n_gen) / (t - t0), n_show / (t - t0), p_err());
    { char b[400] = ""; lsw_nhip_bao(b, sizeof b); say("   %s", b); }
    n_real = n_gen = n_skip = n_show = 0; t0 = t;
}

int cv_lsfg_present(int ww, int wh, int moi)
{
    int r = 0;
    LswPlan p;
    if (ww <= 0 || wh <= 0) return 0;
    if (!state) start(ww, wh);
    n_show++;
    if (!moi) return 0;
    n_real++;
    cf_overlay_beat(ww, wh);
    if (state != 1) { if (p_err) report(); return 0; }
    p_dis(GL_SCISSOR_TEST);
    if (!real_tex || rw != ww || rh != wh) {
        GLint old; p_get(0x8069, &old);
        if (real_tex) p_deltex(1, &real_tex);
        p_gentex(1, &real_tex); p_bindtex(GL_TEXTURE_2D, real_tex); p_storage(GL_TEXTURE_2D, 1, GL_RGBA8, ww, wh);
        p_bindtex(GL_TEXTURE_2D, old);
        rw = ww; rh = wh;
    }
    /* giu anh that cho lan hien sau */
    p_bindfb(GL_READ_FRAMEBUFFER, 0);
    p_bindfb(GL_DRAW_FRAMEBUFFER, fb_a);
    p_fbtex(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, real_tex, 0);
    p_blit(0, 0, ww, wh, 0, 0, ww, wh, GL_COLOR_BUFFER_BIT, GL_NEAREST);
    have_real = 1;
    p = lsw_schedule(now_s(), true, true);
    if (p.reset_history) lsw_gl_reset(g);
    if (p.passthrough || !p.update_history) n_skip++;
    else {
        p_bindfb(GL_READ_FRAMEBUFFER, fb_a);
        p_bindfb(GL_DRAW_FRAMEBUFFER, fb_b);
        p_fbtex(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, lsw_gl_input_texture(g), 0);
        p_blit(0, 0, ww, wh, 0, 0, lsw_gl_width(g), lsw_gl_height(g), GL_COLOR_BUFFER_BIT, GL_LINEAR);
        lsw_nhip_tinh(&p);
        save(); lsw_gl_timestamps(g, p.timestamps, p.count); lsw_gl_run(g); restore();
        if (lsw_gl_ready(g) && p.count > 0) {
            p_bindfb(GL_READ_FRAMEBUFFER, fb_b);
            p_fbtex(GL_READ_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, lsw_gl_generated_texture(g, 0), 0);
            p_bindfb(GL_DRAW_FRAMEBUFFER, 0);
            p_blit(0, 0, lsw_gl_width(g), lsw_gl_height(g), 0, 0, ww, wh, GL_COLOR_BUFFER_BIT, GL_LINEAR);
            n_gen++; __atomic_add_fetch(&extra, 1, __ATOMIC_RELAXED);
            r = 1;
        }
    }
    p_bindfb(GL_FRAMEBUFFER, 0);
    lsw_nhip_nhan(r, 0);
    report();
    return r;
}

int cv_lsfg_reshow(int ww, int wh)
{
    if (state != 1 || !have_real || rw != ww || rh != wh) return 0;
    p_dis(GL_SCISSOR_TEST);
    p_bindfb(GL_READ_FRAMEBUFFER, fb_a);   /* real_tex */
    p_bindfb(GL_DRAW_FRAMEBUFFER, 0);
    p_blit(0, 0, ww, wh, 0, 0, ww, wh, GL_COLOR_BUFFER_BIT, GL_NEAREST);
    p_bindfb(GL_FRAMEBUFFER, 0);
    lsw_nhip_nhan(0, 0);
    return 1;
}
