# va_do_cv.py <pc dir> : do GPU (glReadPixels khi co /config/lay_mau/do_gpu.txt) + nx_lay_mau cho recvx. Bak .bak-20261225v
import sys, shutil, os
H = sys.argv[1].rstrip('/') + '/'
def mo(f):
    if not os.path.exists(H + f + '.bak-20261225v'): shutil.copy(H + f, H + f + '.bak-20261225v')
    return open(H + f + '.bak-20261225v', encoding='utf-8').read()
def thay(s, a, b): assert s.count(a) == 1, (s.count(a), a[:80]); return s.replace(a, b)
f = 'switch/lsfg/lsfg_cv.c'; s = mo(f)
s = thay(s, 'int cv_lsfg_on(void) {', '''static double d_cpu, d_gpu, d_max, d_gmax, d_ra;
extern void nx_lay_mau_toi(void);
static void do_khung(void)
{   /* cpu = tu luc tra ra o khung truoc toi gio (co ca cho); gpu = phan GPU con lai khi CPU da xong */
    static int bat = -1; double a = now_s();
    nx_lay_mau_toi();
    if (bat < 0) { FILE* q = fopen("sdmc:/config/lay_mau/do_gpu.txt", "r"); bat = q != NULL; if (q) fclose(q); }
    if (d_ra > 0) { double c = (a - d_ra) * 1000; d_cpu += c; if (c > d_max) d_max = c; }
    if (bat) { static void (*rp)(GLint, GLint, GLsizei, GLsizei, GLenum, GLenum, void*); GLint px; if (!rp) *(void**)&rp = eglGetProcAddress("glReadPixels");
        p_bindfb(GL_READ_FRAMEBUFFER, 0); rp(0, 0, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, &px); double c = (now_s() - a) * 1000; d_gpu += c; if (c > d_gmax) d_gmax = c; }
}
int cv_lsfg_on(void) {''')
s = thay(s, '    { char b[400] = ""; lsw_nhip_bao', '''    { extern unsigned nx_vong_cho_cv(void); say("   CPU %.2f ms/khung (max %.1f) | GPU con lai %.2f (max %.1f) | vong cho %u", n_real ? d_cpu / n_real : 0, d_max, n_real ? d_gpu / n_real : 0, d_gmax, nx_vong_cho_cv()); d_cpu = d_gpu = d_max = d_gmax = 0; }
    { char b[400] = ""; lsw_nhip_bao''')
s = thay(s, '    p_dis(GL_SCISSOR_TEST);\n    if (!real_tex ||', '    do_khung();\n    p_dis(GL_SCISSOR_TEST);\n    if (!real_tex ||')
s = thay(s, '    lsw_nhip_nhan(r, 0);\n    report();\n    return r;', '    lsw_nhip_nhan(r, 0);\n    report();\n    d_ra = now_s();\n    return r;')
open(H + f, 'w', encoding='utf-8').write(s)
f = 'CMakeLists.txt'; s = mo(f); q = '/mnt/c/port/tools/mau_ma_switch/nx_lay_mau.c'
k = '  target_sources(recvx PRIVATE "/mnt/c/port/tools/mau_ma_switch/rung_hd/rung_hd.cpp")\n'
s = thay(s, k, k + '  target_sources(recvx PRIVATE "%s")\n  set_source_files_properties("%s" PROPERTIES SKIP_PRECOMPILE_HEADERS ON COMPILE_FLAGS "-O2 -isystem /opt/devkitpro/libnx/include")\n' % (q, q))
open(H + f, 'w', encoding='utf-8').write(s)
f = H + 'src/gs/gs_gl.c'; s = open(f, encoding='utf-8').read()
if 'nx_vong_cho_cv' not in s:
    a = 'static void clip_distances(int on)\n'; s = thay(s, a, 'unsigned nx_vong_cho_cv(void) { return vong_v.cho + vong_i.cho; }\n' + a if 'vong_v' in s else 'unsigned nx_vong_cho_cv(void) { return 9999; }\n' + a)
    open(f, 'w', encoding='utf-8').write(s)
print('va do cv xong')
