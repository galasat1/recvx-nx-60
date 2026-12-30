# va_mat_cv.py <face_bh.c> : chan vang hiem gap 25/12 (exception trong _fmCnkCalcMuscle, luc bat dau su kien o RM_0000): bang co mat rac -> mnum qua co mvec -> tro rac.
import sys, shutil, os
f = sys.argv[1]; b = f + '.bak-20261225v'
if not os.path.exists(b): shutil.copy(f, b)
s = open(b, encoding='utf-8').read(); a = '''        sum = 0;
        
        m = 0;
        
        mvp = mvec;
        mrp = mrate;
'''
i = s.index('void _fmCnkCalcMuscle(MASK_WORK* fm)'); j = s.index('void _fmCnkCalcJaw(MASK_WORK* fm)', i); k = s[i:j]; assert k.count(a) == 1, k.count(a)
k = k.replace(a, '#ifdef TARGET_PC\n        if ((unsigned int)list->mnum > sizeof(mvec) / sizeof(mvec[0])) {   /* du lieu mat chua san sang */\n            extern void host_log(const char*, ...); static int dem; if (dem++ < 20) host_log("mat: bo qua, fm %p lnum %d mnum %d id %d list %08X vlist %08X\\n", (void*)fm, (int)fm->lnum, (int)list->mnum, (int)list->id, (unsigned)fm->list, (unsigned)fm->vlist); return; }\n#endif\n' + a)
open(f, 'w', encoding='utf-8', newline='').write(s[:i] + k + s[j:]); print('va mat cv xong')

