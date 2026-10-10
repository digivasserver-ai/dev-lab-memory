// inject: write a synthetic key event to a raw evdev node (test harness only)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <linux/input.h>
int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: inject <node> <code> <value>\n"); return 2; }
    int fd = open(argv[1], O_RDWR);
    if (fd < 0) { perror("open"); return 1; }
    struct input_event e; memset(&e, 0, sizeof e);
    e.type = EV_KEY; e.code = (unsigned short)atoi(argv[2]); e.value = atoi(argv[3]);
    if (write(fd, &e, sizeof e) != (ssize_t)sizeof e) { perror("write"); return 1; }
    close(fd); return 0;
}
