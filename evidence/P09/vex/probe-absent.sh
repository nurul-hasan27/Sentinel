ls /usr/lib | grep -i -E 'gnutls|wolfssl|libssh2|libvnc|sqlite|pcre|python|libz|libcurl' | head -n 20
grep -rn -i dyna /etc/rsyslog.conf /etc/rsyslog.d 2>/dev/null | head -n 3; echo rs=done
ls /usr/bin | grep -c .
