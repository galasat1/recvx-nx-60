#!/bin/bash
# build_cv_wsl.sh : build recvx.nro co LSFG (goi them o ~/cv_lsfg/pf, lay bang goi.sh)
F=~/cv_lsfg/pf/opt/devkitpro/portlibs/switch
sed -i "s#\$(DEVKITPRO)/portlibs/switch#$F#g; s#\${DEVKITPRO}/portlibs/switch#$F#g; s#/opt/devkitpro/portlibs/switch#$F#g; s#$HOME/cv_lsfg/pf$HOME/cv_lsfg/pf#$HOME/cv_lsfg/pf#g" $F/lib/pkgconfig/*.pc
export DEVKITPRO=/opt/devkitpro PATH=/opt/devkitpro/devkitA64/bin:/opt/devkitpro/tools/bin:$PATH
cat > ~/cv_lsfg/pkgcfg <<E
#!/bin/bash
export PKG_CONFIG_PATH=$F/lib/pkgconfig PKG_CONFIG_LIBDIR=/opt/devkitpro/portlibs/switch/lib/pkgconfig PKG_CONFIG_SYSROOT_DIR=
exec pkg-config --static "\$@"
E
chmod +x ~/cv_lsfg/pkgcfg
cd ~/cv_lsfg/src; [ -f build-switch/build.ninja ] || rm -rf build-switch
# toolchain tu noi co cua no vao sau CFLAGS/LDFLAGS (khong dat -DCMAKE_C_FLAGS: se de mat co cua toolchain)
export CFLAGS=-I$F/include CXXFLAGS=-I$F/include LDFLAGS=-L$F/lib
bash scripts/build-switch.sh -DPKG_CONFIG_EXECUTABLE=$HOME/cv_lsfg/pkgcfg -- -j${JOBS:-6} -k 20 recvx_nro > ~/cv_lsfg/build.log 2>&1 \
 && { ls -la build-switch/pc/recvx.nro; echo BUILD_XONG; } || { grep -iE 'error|undefined|cannot find' ~/cv_lsfg/build.log | head -30; echo BUILD_LOI; }
