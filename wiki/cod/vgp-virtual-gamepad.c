// vgp - virtual gamepad bridge: BT keyboard + mouse -> uinput gamepad
// Runs as uid 2000 (shell/uhid group), same uid Shizuku uses. No root.
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <errno.h>
#include <poll.h>
#include <sys/ioctl.h>
#include <linux/uinput.h>
#include <linux/input.h>

#define KB_NODE "/dev/input/event10"
#define MS_NODE "/dev/input/event9"

static int emit(int fd, int type, int code, int val) {
    struct input_event e;
    memset(&e, 0, sizeof e);
    e.type = (unsigned short)type;
    e.code = (unsigned short)code;
    e.value = val;
    if (write(fd, &e, sizeof e) != (ssize_t)sizeof e) {
        fprintf(stderr, "write failed: %s\n", strerror(errno));
        return -1;
    }
    return 0;
}
static void send_sync(int fd) { emit(fd, EV_SYN, SYN_REPORT, 0); }

/* left stick, driven by WASD */
static int lx = 0, ly = 0;
/* right stick, driven by mouse deltas (accumulated, clamped) */
static int rx = 0, ry = 0;
#define STICK_MAX 32000

static void clamp_stick(void) {
    if (rx >  STICK_MAX) rx =  STICK_MAX;
    if (rx < -STICK_MAX) rx = -STICK_MAX;
    if (ry >  STICK_MAX) ry =  STICK_MAX;
    if (ry < -STICK_MAX) ry = -STICK_MAX;
}

static void set_left(int fd) {
    emit(fd, EV_ABS, ABS_X, lx);
    emit(fd, EV_ABS, ABS_Y, ly);
}

int main(void) {
    int ufd = open("/dev/uinput", O_WRONLY | O_NONBLOCK);
    if (ufd < 0) { fprintf(stderr, "open /dev/uinput: %s\n", strerror(errno)); return 1; }

    if (ioctl(ufd, UI_SET_EVBIT, EV_KEY) < 0 ||
        ioctl(ufd, UI_SET_EVBIT, EV_ABS) < 0 ||
        ioctl(ufd, UI_SET_EVBIT, EV_SYN) < 0) { perror("SET_EVBIT"); return 1; }

    const int keys[] = { BTN_SOUTH, BTN_EAST, BTN_NORTH, BTN_WEST,
                         BTN_TL, BTN_TR, BTN_START, BTN_SELECT, BTN_MODE,
                         BTN_THUMBL, BTN_THUMBR };
    for (unsigned i = 0; i < sizeof keys / sizeof *keys; i++)
        ioctl(ufd, UI_SET_KEYBIT, keys[i]);

    const int axes[] = { ABS_X, ABS_Y, ABS_RX, ABS_RY, ABS_Z, ABS_RZ,
                         ABS_HAT0X, ABS_HAT0Y };
    for (unsigned i = 0; i < sizeof axes / sizeof *axes; i++)
        ioctl(ufd, UI_SET_ABSBIT, axes[i]);

    struct uinput_setup setup;
    memset(&setup, 0, sizeof setup);
    setup.id.bustype = BUS_VIRTUAL;   /* 0x06 */
    setup.id.vendor  = 0x045E;        /* Microsoft VID */
    setup.id.product = 0x02EA;
    setup.id.version = 0x0110;
    snprintf(setup.name, UINPUT_MAX_NAME_SIZE, "Xbox Wireless Controller");
    if (ioctl(ufd, UI_DEV_SETUP, &setup) < 0) { perror("UI_DEV_SETUP"); return 1; }
    if (ioctl(ufd, UI_DEV_CREATE) < 0) { perror("UI_DEV_CREATE"); return 1; }
    fprintf(stderr, "vgp: virtual gamepad created\n");

    int kfd = open(KB_NODE, O_RDONLY | O_NONBLOCK);
    int mfd = open(MS_NODE, O_RDONLY | O_NONBLOCK);
    if (kfd < 0 || mfd < 0) fprintf(stderr, "vgp: warning: kb=%d ms=%d\n", kfd, mfd);

    set_left(ufd); send_sync(ufd);

    struct pollfd pfd[2] = { { kfd, POLLIN, 0 }, { mfd, POLLIN, 0 } };
    struct input_event e;
    for (;;) {
        int n = poll(pfd, 2, -1);
        if (n < 0) { if (errno == EINTR) continue; perror("poll"); break; }
        for (int i = 0; i < 2; i++) {
            if (!(pfd[i].revents & POLLIN)) continue;
            int is_kb = (i == 0);
            while (read(is_kb ? kfd : mfd, &e, sizeof e) == (ssize_t)sizeof e) {
                if (is_kb && e.type == EV_KEY) {
                    int d = (e.value != 0);
                    switch (e.code) {
                    case KEY_W: ly = d ? -STICK_MAX : 0; set_left(ufd); send_sync(ufd); break;
                    case KEY_S: ly = d ?  STICK_MAX : 0; set_left(ufd); send_sync(ufd); break;
                    case KEY_A: lx = d ? -STICK_MAX : 0; set_left(ufd); send_sync(ufd); break;
                    case KEY_D: lx = d ?  STICK_MAX : 0; set_left(ufd); send_sync(ufd); break;
                    case KEY_SPACE: emit(ufd, EV_KEY, BTN_SOUTH, d); send_sync(ufd); break; /* jump/fire */
                    case KEY_R:    emit(ufd, EV_KEY, BTN_NORTH, d); send_sync(ufd); break; /* reload */
                    case KEY_C:    emit(ufd, EV_KEY, BTN_EAST,  d); send_sync(ufd); break; /* crouch */
                    case KEY_Z:    emit(ufd, EV_KEY, BTN_WEST,  d); send_sync(ufd); break; /* prone */
                    case KEY_V:    emit(ufd, EV_KEY, BTN_THUMBR,d); send_sync(ufd); break; /* knife */
                    case KEY_G:    emit(ufd, EV_KEY, BTN_THUMBL,d); send_sync(ufd); break;
                    case KEY_E:    emit(ufd, EV_KEY, BTN_TR,    d); send_sync(ufd); break; /* RB */
                    case KEY_LEFTSHIFT:emit(ufd, EV_KEY, BTN_TL,    d); send_sync(ufd); break;
                    case KEY_F:    emit(ufd, EV_KEY, BTN_SELECT, d); send_sync(ufd); break; /* grenade */
                    case KEY_TAB:  emit(ufd, EV_KEY, BTN_START,  d); send_sync(ufd); break;
                    case KEY_ESC: emit(ufd, EV_KEY, BTN_MODE, d); send_sync(ufd); break;
                    case KEY_1: emit(ufd, EV_ABS, ABS_HAT0X, d ? STICK_MAX : 0); send_sync(ufd); break; /* DpadL = weapon1 */
                    case KEY_2: emit(ufd, EV_ABS, ABS_HAT0Y, d ? STICK_MAX : 0); send_sync(ufd); break; /* DpadR = weapon2 */
                    }
                } else if (!is_kb && e.type == EV_KEY) {
                    int d = (e.value != 0);
                    if (e.code == BTN_LEFT)  { emit(ufd, EV_ABS, ABS_RZ, d ? STICK_MAX : 0); send_sync(ufd); } /* RT = FIRE */
                    if (e.code == BTN_RIGHT) { emit(ufd, EV_ABS, ABS_Z,  d ? STICK_MAX : 0); send_sync(ufd); } /* LT = ADS  */
                    if (e.code == BTN_MIDDLE){ emit(ufd, EV_KEY, BTN_THUMBR, d); send_sync(ufd); }
                } else if (!is_kb && e.type == EV_REL) {
                    if (e.code == REL_X) { rx += e.value * 22; clamp_stick();
                        emit(ufd, EV_ABS, ABS_RX, rx); }
                    if (e.code == REL_Y) { ry += e.value * 22; clamp_stick();
                        emit(ufd, EV_ABS, ABS_RY, ry); }
                    send_sync(ufd);
                }
            }
        }
    }
    ioctl(ufd, UI_DEV_DESTROY);
    close(ufd);
    return 0;
}
