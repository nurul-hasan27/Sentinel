/* fd_shim.c — flat C wrapper around libpldm's PLDM firmware-device responder (pldm_fd_*), for Python ctypes.
 * Plain English: the accelerator emulator asks this thin layer to speak the firmware-update protocol (PLDM type 5);
 * libpldm does the protocol, Python decides what to do with the bytes (store, verify, activate).
 * Block/ADR: docs/adr/0028-device-side-firmware-and-banks.md. Licence of libpldm: Apache-2.0 OR GPL-2.0-or-later. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <libpldm/firmware_fd.h>

typedef struct {
	uint8_t (*data)(uint32_t offset, const uint8_t *buf, uint32_t len);
	uint8_t (*verify)(void);
	uint8_t (*apply)(void);
	uint8_t (*activate)(int self_contained, uint16_t *est_s);
	uint8_t (*update_component)(int update, uint16_t cls, uint16_t id, uint32_t stamp, const char *ver, uint32_t size, uint32_t flags);
	void (*cancel)(void);
} sfd_cb;

struct sfd {
	struct pldm_fd *fd;
	sfd_cb cb;
	struct pldm_descriptor desc[2];
	uint8_t uuid[16];
	uint8_t vendor[64];
	struct pldm_firmware_component_standalone comp;
	const struct pldm_firmware_component_standalone *comps[1];
	struct pldm_firmware_update_component cur;
	uint32_t xfer;
};

static struct sfd *S(void *c) { return c; }

static int op_ids(void *c, uint8_t *n, const struct pldm_descriptor **d) { *n = 2; *d = S(c)->desc; return 0; }
static int op_comps(void *c, uint16_t *n, const struct pldm_firmware_component_standalone ***e) {
	*n = 1; *e = (const struct pldm_firmware_component_standalone **)S(c)->comps; return 0; }
static int op_imageset(void *c, struct pldm_firmware_string *a, struct pldm_firmware_string *p) {
	*a = S(c)->comp.active_ver.str; memset(p, 0, sizeof(*p)); p->str_type = PLDM_STR_TYPE_UNKNOWN; return 0; }
static enum pldm_component_response_codes op_update(void *c, bool update, const struct pldm_firmware_update_component *cp) {
	struct sfd *s = S(c);
	char v[PLDM_FIRMWARE_MAX_STRING + 1] = {0};
	memcpy(v, cp->version.str_data, cp->version.str_len);
	if (update) s->cur = *cp;
	return s->cb.update_component(update, cp->comp_classification, cp->comp_identifier, cp->comp_comparison_stamp, v, cp->comp_image_size, cp->update_option_flags.value);
}
static uint32_t op_xfer(void *c, uint32_t ua_max) { uint32_t x = S(c)->xfer; return x && x < ua_max ? x : ua_max; }
static uint8_t op_data(void *c, uint32_t off, const uint8_t *d, uint32_t len, const struct pldm_firmware_update_component *cp) {
	(void)cp; return S(c)->cb.data(off, d, len); }
static uint8_t op_verify(void *c, const struct pldm_firmware_update_component *cp, bool *pend, uint8_t *pct) {
	(void)cp; (void)pend; (void)pct; return S(c)->cb.verify(); }
static uint8_t op_apply(void *c, const struct pldm_firmware_update_component *cp, bool *pend, uint8_t *pct) {
	(void)cp; (void)pend; (void)pct; return S(c)->cb.apply(); }
static uint8_t op_activate(void *c, bool sc, uint16_t *est) { return S(c)->cb.activate(sc, est); }
static void op_cancel(void *c, const struct pldm_firmware_update_component *cp) { (void)cp; S(c)->cb.cancel(); }
static uint64_t op_now(void *c) { (void)c; struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (uint64_t)t.tv_sec * 1000 + t.tv_nsec / 1000000; }

static const struct pldm_fd_ops OPS = {
	.device_identifiers = op_ids, .components = op_comps, .imageset_versions = op_imageset,
	.update_component = op_update, .transfer_size = op_xfer, .firmware_data = op_data, .verify = op_verify,
	.apply = op_apply, .activate = op_activate, .cancel_update_component = op_cancel, .now = op_now,
};

static void set_ver(struct pldm_firmware_version *v, const char *s, uint32_t stamp) {
	memset(v, 0, sizeof(*v)); v->comparison_stamp = stamp; v->str.str_type = PLDM_STR_TYPE_ASCII;
	v->str.str_len = (uint8_t)strnlen(s, PLDM_FIRMWARE_MAX_STRING); memcpy(v->str.str_data, s, v->str.str_len);
}

struct sfd *sfd_new(const uint8_t uuid[16], uint16_t cls, uint16_t id, const char *active, uint32_t stamp, const sfd_cb *cb, uint32_t xfer) {
	struct sfd *s = calloc(1, sizeof(*s)); if (!s) return NULL;
	s->cb = *cb; s->xfer = xfer; memcpy(s->uuid, uuid, 16);
	s->desc[0].descriptor_type = 0x0002; s->desc[0].descriptor_length = 16; s->desc[0].descriptor_data = s->uuid;   /* UUID descriptor */
	/* vendor-defined descriptor titled "OpenBMC.Name": the BMC's update agent names the device after it (pldm inventory_manager.cpp) */
	{ const char *title = "OpenBMC.Name", *name = "Sentinel_Accelerator"; uint8_t *v = s->vendor;
	  *v++ = 1; *v++ = (uint8_t)strlen(title); memcpy(v, title, strlen(title)); v += strlen(title); memcpy(v, name, strlen(name)); v += strlen(name);
	  s->desc[1].descriptor_type = 0xFFFF; s->desc[1].descriptor_length = (uint16_t)(v - s->vendor); s->desc[1].descriptor_data = s->vendor; }
	s->comp.comp_classification = cls; s->comp.comp_identifier = id; s->comp.comp_classification_index = 0;
	set_ver(&s->comp.active_ver, active, stamp);
	s->comp.pending_ver.str.str_type = PLDM_STR_TYPE_UNKNOWN;
	s->comp.comp_activation_methods.value = 0x0007;           /* bit 0 automatic, bit 1 self-contained (P07h R3), bit 2 medium-specific reset */
	s->comps[0] = &s->comp;
	s->fd = pldm_fd_new(&OPS, s, NULL);
	if (!s->fd) { free(s); return NULL; }
	return s;
}
void sfd_set_active(struct sfd *s, const char *ver, uint32_t stamp) { set_ver(&s->comp.active_ver, ver, stamp); }
int sfd_handle(struct sfd *s, uint8_t tid, const void *in, size_t n, void *out, size_t *olen) { return pldm_fd_handle_msg(s->fd, tid, in, n, out, olen); }
int sfd_progress(struct sfd *s, void *out, size_t *olen, uint8_t *tid) { return pldm_fd_progress(s->fd, out, olen, tid); }
void sfd_free(struct sfd *s) { if (s) { free(s->fd); free(s); } }
