for lib in libcurl libssl libcrypto libexpat libsqlite3 libz.so libpcre2 libvncclient libvncserver libcereal libuuid libblkid libmount; do
  echo "== $lib: $(grep -l "$lib" /usr/bin/* /usr/sbin/* /usr/libexec/* /usr/lib/*.so* /lib/*.so* /usr/lib/systemd/systemd* /usr/lib/systemd/*/* 2>/dev/null | xargs -n1 basename 2>/dev/null | sort -u | head -n 40 | tr '\n' ' ')"
done
echo "== binaries present:"; ls /usr/bin/curl /usr/bin/sqlite3 /usr/bin/python3* /usr/bin/lrz /usr/bin/lrb /usr/bin/lsz /usr/bin/tpm2_checkquote /usr/bin/openssl /usr/bin/c_rehash /usr/sbin/rsyslogd /usr/bin/awk /bin/ash 2>&1 | head -n 20
echo "== busybox applets awk/ash:"; busybox --list 2>/dev/null | grep -E "^(awk|ash|sh)$"
echo "== rsyslog dynaFile:"; grep -rn "dynaFile\|DynaFile\|dynafile" /etc/rsyslog* 2>/dev/null | head -n 3
echo "== listening:"; ss -ltnp 2>/dev/null | head -n 12
