# va_vong_cv.py <gs_gl.c> : buffer dinh/chi so -> buffer vong persistent (nx_gl_vong.h), het cap lai 35,7 MB moi khi day. Hinh khong doi. Bak .bak-20261225v
import sys, shutil, os
p = sys.argv[1]; B = p + '.bak-20261225v'
if not os.path.exists(B): shutil.copy(p, B)
s = open(B, encoding='utf-8').read()
def thay(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
thay('#define VBO_VERTS (MAX_VERTS * 8)\n', '#define VBO_VERTS (MAX_VERTS * 8)\n#include "/mnt/c/port/tools/mau_ma_switch/nx_gl_vong.h"\nstatic NxVong vong_v, vong_i;   /* Me 25/12: 4 x 8 MB dinh, 4 x 1 MB chi so; map = 0 -> duong cu */\n')
thay('    glGenVertexArrays(1, &vao);\n', '    if (nx_vong_nap((void *(*)(const char *))SDL_GL_GetProcAddress)) { nx_vong_tao(&vong_v, GL_ARRAY_BUFFER, 8u << 20); nx_vong_tao(&vong_i, GL_ELEMENT_ARRAY_BUFFER, 1u << 20); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0); }\n    glGenVertexArrays(1, &vao);\n')
thay('    glGenBuffers(1, &vbo);\n', '    if (vong_v.map) vbo = vong_v.buf; else glGenBuffers(1, &vbo);\n')
thay('        if (!i) glBufferData(GL_ARRAY_BUFFER, VBO_VERTS * sizeof(GlVertex), NULL, GL_STREAM_DRAW);\n        glEnable', '        if (!i && !vong_v.map) glBufferData(GL_ARRAY_BUFFER, VBO_VERTS * sizeof(GlVertex), NULL, GL_STREAM_DRAW);\n        glEnable')
thay('    glGenBuffers(1, &ibo);\n', '    if (vong_i.map) ibo = vong_i.buf; else glGenBuffers(1, &ibo);\n')
thay('    glBufferData(GL_ELEMENT_ARRAY_BUFFER, IBO_IDX * sizeof(uint16_t), NULL, GL_STREAM_DRAW);\n\n', '    if (!vong_i.map) glBufferData(GL_ELEMENT_ARRAY_BUFFER, IBO_IDX * sizeof(uint16_t), NULL, GL_STREAM_DRAW);\n\n')
thay('        static int vbo_next, ibo_next;\n        if (vbo_next + vcount > VBO_VERTS) {', '''        static int vbo_next, ibo_next;
        void* mp; long mo;
        if (vong_v.map) {   /* mot lo toi da 4,46 MB < 1 doan 8 MB nen luon xin duoc */
            if (vcount) { mo = nx_vong_xin(&vong_v, vcount * sizeof(GlVertex), sizeof(GlVertex), &mp); memcpy(mp, vbuf, vcount * sizeof(GlVertex)); vbo_first = (int)(mo / (long)sizeof(GlVertex)); }
        } else {
        if (vbo_next + vcount > VBO_VERTS) {''')
thay('        vbo_next += vcount;\n        if (ibo_next + icount > IBO_IDX) {', '''        vbo_next += vcount;
        }
        if (vong_i.map) {
            if (icount) {
                mo = nx_vong_xin(&vong_i, icount * sizeof(uint16_t), 2, &mp); ibo_first = (int)(mo / 2);
                if (!nsruns) memcpy(mp, ibuf, icount * sizeof(uint16_t));
                else for (int r = 0, at = 0; r <= nsruns; r++) {
                    int end = r < nsruns ? sruns[r].start : icount;
                    if (end > at) memcpy((uint16_t*)mp + at, ibuf + at, (size_t)(end - at) * sizeof(uint16_t));
                    if (r < nsruns) at = sruns[r].start + sruns[r].count;
                }
            }
        } else {
        if (ibo_next + icount > IBO_IDX) {''')
thay('        ibo_next += icount;\n    }\n', '        ibo_next += icount;\n        }\n    }\n')
open(p, 'w', encoding='utf-8').write(s); print('va vong cv xong')
