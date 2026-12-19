/* SPDX-License-Identifier: GPL-3.0-or-later
 * Awig OS freestanding body. Copyright (C) Kelvin Chau.
 * Licensed under the GNU General Public License, version 3 or later.
 * See LICENSE and LICENSING.md at the public repository root. */
/* Awig OS body — the five record acts, self-checked on the metal (C7 P3b-2; A1/A2).
 *
 * disk_selfcheck() performs each of the five record acts on the body's OWN disk and proves each is
 * FUNCTIONAL, not merely present — writing and reading back through the block device, so a PASS
 * means the bytes actually rode the disk. Each act prints CHECK <ACT>: PASS/FAIL on the serial
 * line; a planted fault (a -D flag, see build.sh) reds exactly its act — the check can fail (A2).
 *
 *   record-pen         append a record, read it back equal; the append-only guard REFUSES an
 *                      in-place overwrite of the record, and the head survives it
 *   atomic-write-once  a blob written once, read back durable; a SECOND write to the same id is
 *                      refused and does NOT corrupt the first bytes (write-once)
 *   remove             a blob removed and gone; a remove of the RECORD is refused (blobs only)
 *   body-read          a walk that enumerates exactly the body's own present files
 *   founding-pack-read  the pack read from the disk, its crc equal to the recorded pack's
 *
 * disk_verify_persisted() runs on a REBOOT (a record already present): it reads record #0 and the
 * write-once blob back from disk and confirms they survived the reboot — durability across an
 * actual reboot, the state a fast no-reboot loop never visits (§A33). Read whole; guest-only.
 */
#include "body.h"
#include "disk.h"

/* C7 P3b-5a-ii — the /rec/ namespace acts' body-side proof lives in serve.c; the DISK phase (this file,
 * called by kmain) is where the record disk is mounted fresh, so it drives the NS self-check here. It
 * prints its OWN CHECK NS-A2/A3/A4/A5 + NS-ACTS lines and its result is kept SEPARATE from ACTS (the
 * five P3b-2 record acts), so this addition does not couple the P3b-2 aggregate to the namespace acts. */
int serve_ns_selfcheck(void);

/* The fixed self-check payloads — shared by the fresh self-check and the reboot verification so the
 * two boots compare against the same known bytes. */
const char DISK_RECORD0[]     = "{\"actor\":\"BODY\",\"action\":\"record-pen\",\"object\":\"self-check\",\"seq\":0}";
const char DISK_BLOB_SELF_A[] = "Awig OS body write-once blob self-a: durable, written exactly once.";

static int check_record_pen(void) {
    uint32_t n = str_len(DISK_RECORD0);
    uint32_t start = 0;
    if (fs_record_append((const uint8_t *)DISK_RECORD0, n, &start) != 0) { return 0; }

    uint8_t back[256]; uint32_t blen = 0;
    int equal = (fs_record_read(start, back, sizeof(back), &blen) == 0)
                && blen == n && mem_eq(back, DISK_RECORD0, n);

    /* the append-only guard REFUSES an in-place overwrite of the record (off 0 is not the tail). */
    uint32_t dummy = 0;
    int refused = (fs_record_write_at(0, (const uint8_t *)"X", 1, &dummy) != 0);

    /* and the record head is UNCHANGED after the refused overwrite. */
    uint8_t head[256]; uint32_t hlen = 0;
    int head_intact = (fs_record_read(start, head, sizeof(head), &hlen) == 0)
                      && hlen == n && mem_eq(head, DISK_RECORD0, n);

    return equal && refused && head_intact;
}

/* ── C7 P7b — THE DEVICE-DISCOVERY EMITTER (design/54 §7 P7b; §3 B7 second half + B10; archi :4605) ──
 * At bring-up the body records ONE discovery row per device it performs over the settled three-device
 * list (block, network, clock; Q4 :3919), each an append riding the EXISTING record-pen act
 * (fs_record_append — no new act kind, ACT_KINDS stays 12), its payload naming the identity the body
 * EXPORTS at bring-up:
 *   block    ata_present's verdict (present/absent)
 *   network  net_wire_selfcheck's class (PASS/ABSENT/FAIL) + the MAC net_nic_bringup exports —
 *            NEVER the file-static PCI vendor/device id / slot / BAR (net.c keeps pci_find_virtio_net,
 *            g_dev, g_iobase and the pci_cfg_read helpers file-static and never exports them to kmain;
 *            re-probing them would edit a driver or add a PARALLEL probe — the precision, archi :4605)
 *   clock    rtc_read's presence (a plausible calendar time) + clock_epoch_seconds' epoch
 * Each row is appended, READ BACK from the record equal (it actually rode the disk — L19, a real
 * probe, never a fabricated event) and printed for the acceptance to trace to the real probe results.
 * This lives BESIDE check_record_pen in the boot member: the device DRIVERS ata.c/clock.c/net.c are
 * BYTE-UNCHANGED (only a boot-time append is added, here — never in the drivers); no new src/awigos/body
 * file, so ATTESTED stays 88.
 *
 * PLANT_DISCOVERY_PHANTOM (A1 near-miss — a check that CAN fail): the network row records a PHANTOM
 * present (class=PASS) even when the probe found the NIC ABSENT — so a boot with no NIC records a row
 * whose identity DISAGREES with the real net class, and the acceptance's trace check reds. A REAL
 * divergence between the recorded identity and the probe, never a flag toggling a verdict. */
static const char DD_HEX[] = "0123456789abcdef";

static uint32_t dd_put_str(uint8_t *buf, uint32_t pos, const char *s) {
    uint32_t n = str_len(s);
    for (uint32_t i = 0; i < n; i++) { buf[pos + i] = (uint8_t)s[i]; }
    return pos + n;
}
static uint32_t dd_put_hex32(uint8_t *buf, uint32_t pos, uint32_t v) {
    buf[pos++] = '0'; buf[pos++] = 'x';
    for (int i = 7; i >= 0; i--) { buf[pos++] = (uint8_t)DD_HEX[(v >> (i * 4)) & 0xF]; }
    return pos;
}
static uint32_t dd_put_hex64(uint8_t *buf, uint32_t pos, uint64_t v) {
    buf[pos++] = '0'; buf[pos++] = 'x';
    for (int i = 15; i >= 0; i--) { buf[pos++] = (uint8_t)DD_HEX[(v >> (i * 4)) & 0xF]; }
    return pos;
}
static uint32_t dd_put_mac(uint8_t *buf, uint32_t pos, const uint8_t mac[6]) {
    for (int i = 0; i < 6; i++) {
        if (i) { buf[pos++] = ':'; }
        buf[pos++] = (uint8_t)DD_HEX[(mac[i] >> 4) & 0xF];
        buf[pos++] = (uint8_t)DD_HEX[mac[i] & 0xF];
    }
    return pos;
}

/* ── C8 P19b (i) — JSON-shaped row builders (archi :5251/:5253: the reader's declared shape decides the
 * writer's — observe/windows.py RecordDeviceWindow reads a record entry whose payload.kind is
 * "device-discovery"; the row IS that shape, not a translated text form). ── */
static uint32_t dd_put_udec64(uint8_t *buf, uint32_t pos, uint64_t v) {
    char tmp[20];
    int n = 0;
    if (v == 0) { buf[pos++] = '0'; return pos; }
    while (v > 0 && n < 20) { tmp[n++] = (char)('0' + (uint32_t)(v % 10u)); v /= 10u; }
    while (n > 0) { buf[pos++] = (uint8_t)tmp[--n]; }
    return pos;
}
/* a JSON string literal: '"' + s, with '"' and '\' escaped, + '"'. ATA model/serial strings are printable
 * ASCII (letters/digits/space/hyphen) in practice; the escape guards the two JSON-significant bytes. */
static uint32_t dd_put_jstr(uint8_t *buf, uint32_t pos, const char *s) {
    buf[pos++] = '"';
    for (uint32_t i = 0; s[i]; i++) {
        if (s[i] == '"' || s[i] == '\\') { buf[pos++] = '\\'; }
        buf[pos++] = (uint8_t)s[i];
    }
    buf[pos++] = '"';
    return pos;
}
/* a JSON string holding a 0x-prefixed 64-bit hex value (wwn / epoch): quoted dd_put_hex64. */
static uint32_t dd_put_jhex64(uint8_t *buf, uint32_t pos, uint64_t v) {
    buf[pos++] = '"';
    pos = dd_put_hex64(buf, pos, v);
    buf[pos++] = '"';
    return pos;
}

/* append one discovery-row payload, read it back from the record equal (it rode the disk — L19), and
 * print the row AS READ BACK (so the serial IS the record read-back the acceptance traces). 1 iff the
 * append succeeded and the read-back is byte-equal. */
static int dd_emit_row(const uint8_t *payload, uint32_t n) {
    uint32_t start = 0;
    if (fs_record_append(payload, n, &start) != 0) {
        serial_puts("DEVICE-DISCOVERY: [append-FAIL]\n");
        return 0;
    }
    uint8_t back[256]; uint32_t blen = 0;
    int equal = (fs_record_read(start, back, sizeof(back), &blen) == 0)
                && blen == n && mem_eq(back, payload, n);
    serial_puts("DEVICE-DISCOVERY: ");
    for (uint32_t i = 0; i < blen; i++) { serial_putc((char)back[i]); }
    serial_puts(equal ? " [readback=ok]\n" : " [readback=FAIL]\n");
    return equal;
}

/* C8 P19b (i) (archi :5251/:5253, option A): each discovery row is now written as ONE record entry in
 * the shape the one declared reader (observe/windows.py RecordDeviceWindow) reads — at least
 * `payload: {kind: "device-discovery", device: ..., ...fields}` — never the old bare-text form (A0's
 * finding: no other on-disk record reader existed for the old form; the P7b acceptance read it off the
 * SERIAL log by regex, re-pointed alongside this change, tests/test_c7_p7b_device_drivers.py). */
static const char DD_JSON_HEAD[] = "{\"payload\":{\"kind\":\"device-discovery\",\"device\":\"";

/* ── C9-P1k — THE TEXT SPLIT, NO OUTPUT CHANGE: each row's TEXT builder, factored OUT of
 * disk_record_device_discovery below, with no disk write of its own — the SAME ONE builder the disk path
 * calls (then dd_emit_row, the disk write) and the pen path calls ALONE (kmain.c's boot-facts, served
 * from RAM, no record mounted). Byte-for-byte the text disk_record_device_discovery built before this
 * split (every #ifdef plant kept exactly where it was) — "never a second copy" (plan §2 item 1). */
static uint32_t dd_build_block_row(uint8_t *buf, int block_present, const struct ata_traits *bt) {
    uint32_t pos;
#ifndef PLANT_P19B_TEXT_ROW
    pos = dd_put_str(buf, 0, DD_JSON_HEAD);
    pos = dd_put_str(buf, pos, "block\",\"present\":");
    pos = dd_put_str(buf, pos, block_present ? "true" : "false");
    if (bt != 0 && bt->valid) {
        pos = dd_put_str(buf, pos, ",\"model\":");   pos = dd_put_jstr(buf, pos, bt->model);
        pos = dd_put_str(buf, pos, ",\"serial\":");  pos = dd_put_jstr(buf, pos, bt->serial);
        pos = dd_put_str(buf, pos, ",\"sectors\":"); pos = dd_put_udec64(buf, pos, bt->sectors);
        if (bt->has_wwn) {
            pos = dd_put_str(buf, pos, ",\"wwn\":"); pos = dd_put_jhex64(buf, pos, bt->wwn);
        }
    }
    pos = dd_put_str(buf, pos, "}}");
#else
    /* the fault (A4d, L19): the block row reverts to the OLD bare-text form — no reader of the record
     * accepts it (is_discovery_row is false: no JSON, no payload.kind), so it reds by a real divergence. */
    pos = dd_put_str(buf, 0, "device-discovery device=block present=");
    pos = dd_put_hex32(buf, pos, (uint32_t)(block_present ? 1 : 0));
#endif
    return pos;
}

/* C8-BODY-NETWORK-ROW-CARRIES-PRESENT (mtr, board :5303/:5307): the ONE declared reader,
 * observe/windows.py RecordDeviceWindow (~:1022), reads `present` off every discovery row to pick
 * appeared/removed — the block and clock entries always carried it; this one did not, so a present
 * NIC read as removed on a real boot (the ii-a close's finding, :5300). `present` is true whenever
 * the card is THERE (class PASS or FAIL — FAIL means the wire round trip failed, not that the card
 * is absent, net_wire_selfcheck's own contract) and false only when class is ABSENT (no device). */
static uint32_t dd_build_network_row(uint8_t *buf, int net_class, const uint8_t net_mac[6], int net_mac_valid) {
    int cls = net_class;          /* 0 PASS, 1 FAIL, 2 ABSENT (net_wire_selfcheck's return) */
#ifdef PLANT_DISCOVERY_PHANTOM
    cls = 0;                      /* THE PLANT: record PRESENT (PASS) whatever the probe found */
#endif
    uint32_t pos = dd_put_str(buf, 0, DD_JSON_HEAD);
    pos = dd_put_str(buf, pos, "network\",");
#ifndef PLANT_P19B_NET_NO_PRESENT
    pos = dd_put_str(buf, pos, "\"present\":");
    pos = dd_put_str(buf, pos, cls == 2 ? "false" : "true");
    pos = dd_put_str(buf, pos, ",");
#else
    /* THE PLANT (L19, C8-BODY-NETWORK-ROW-CARRIES-PRESENT A3): reproduce the defect this plan fixes
     * — drop the present field the reader needs, so a present card reads back as removed. */
#endif
    pos = dd_put_str(buf, pos, "\"class\":\"");
    pos = dd_put_str(buf, pos, cls == 0 ? "PASS" : (cls == 2 ? "ABSENT" : "FAIL"));
    pos = dd_put_str(buf, pos, "\"");
    if (cls == 0 && net_mac_valid) {
        pos = dd_put_str(buf, pos, ",\"mac\":\"");
        pos = dd_put_mac(buf, pos, net_mac);
        pos = dd_put_str(buf, pos, "\"");
    }
    pos = dd_put_str(buf, pos, "}}");
    return pos;
}

static uint32_t dd_build_clock_row(uint8_t *buf, int clock_present, uint64_t clock_epoch) {
    uint32_t pos = dd_put_str(buf, 0, DD_JSON_HEAD);
    pos = dd_put_str(buf, pos, "clock\",\"present\":");
    pos = dd_put_str(buf, pos, clock_present ? "true" : "false");
    pos = dd_put_str(buf, pos, ",\"epoch\":");
    pos = dd_put_jhex64(buf, pos, clock_epoch);
    pos = dd_put_str(buf, pos, "}}");
    return pos;
}

/* ── C9-P3g0c BEGIN — THE REAL MACHINE'S OWN ANSWERS (planning/exec/C9-P3g0c-THE-REAL-MACHINES-OWN-ANSWERS.md) ──
 * A READ-ONLY scan the body makes at bring-up of what the firmware left: the table of parts it published (the
 * root pointer, the table list, the address-translation unit's table, the interrupt table, the DSDT's
 * address) and the PCI configuration it assigned (every function across the bridges, the xHCI's header and
 * capability ids; and, from C9-P3g0d, the same three rows for each NVMe storage controller, up to four: the interrupt
 * line and pin, the command and status words, BAR0 and the capability ids, read from the configuration space only; and, from C9-P3g0e,
 * two rows (`pci-stor`, `pci-stor-caps`) for each OTHER mass-storage controller, class 0x01 of any subclass but NVM Express: the SATA/AHCI,
 * IDE, SCSI and RAID parts, up to four, the same fields from the same configuration space; and, from C9-P3g0f, one `pci-msi` row per
 * MSI or MSI-X capability a described function lists: its offset, control word and, for MSI-X, the table and pending-bit locator dwords, raw). Each finding is ONE observation row written through the emitter's own row shape (device
 * name, present, source, fields), appended to the record and read back equal, and printed AS READ BACK; a
 * summary block is the last thing the boot prints. Nothing here writes to a device: the only port written is
 * the PCI configuration ADDRESS register (0xCF8), the same mechanism net.c reads the NIC with; every table
 * read is a memory read through the direct map (and, from C9-P3g0g, the device registers are LOADED through the uncached reach, never stored to). A table whose address lies above the direct map is NOT read:
 * its row says reached=no with the address the firmware's own table (or the loader's memory map) gave. From C9-P3g0g, each
 * translation unit's status registers and each xHCI's legacy-support ownership word are LOADED from the device's own memory (the body's uncached reach, loads only) into a
 * `fw-dmar-status` row and a `pci-xhci-legsup` row. What the body cannot read from here (the routing method in AML, the MSI-X table's contents and pending bits (the control
 * words are read, from C9-P3g0f)) is written as an `owed` row with the reason. The loader's memory map reaches this file through p3g0c_note_map, called once
 * from kmain right after pmm_init; the summary is printed by p3g0c_finish, called once right before BODY-HALT. */

#ifndef P3G0C_PEN_SCAN
#define P3G0C_PEN_SCAN 1   /* a boot with no record disk (the stick's pen branch) scans too, print-only, in the finish call */
#endif

#define PG_MAXRNG   24
#define PG_MAXTAB   32
#define PG_MAXSC    32
#define PG_MAXDR    8
#define PG_MAXFN    160
#define PG_MAXUSB   8
#define PG_MAXNVME  4   /* C9-P3g0d: NVMe storage controllers (class 0x010802) whose three rows are written */
#define PG_MAXSTOR  4   /* C9-P3g0e: the other mass-storage controllers (class 0x01, not 0x010802) whose two rows are written */

static struct { uint64_t base, len; uint32_t type; } pg_rng[PG_MAXRNG];
static unsigned pg_nrng, pg_nmap, pg_map_valid;
static uint64_t pg_top;

/* the scan's tallies: what the summary prints */
static int pg_scanned, pg_record;
static unsigned pg_rows, pg_ok, pg_over, pg_unreached;
static int pg_rsdp_found, pg_dmar_present, pg_madt_present;
static uint64_t pg_rsdp_at, pg_root_at;
static unsigned pg_rsdp_rev, pg_root_is64, pg_ntab, pg_nrng_unread;
static char pg_sigs[PG_MAXTAB][4];
static unsigned pg_ndrhd, pg_nrmrr, pg_nscope, pg_nioapic, pg_niso, pg_nlapic, pg_nfn, pg_nbus, pg_nbridge, pg_nusb;
static uint64_t pg_regbase[4], pg_ioapic_addr[4], pg_hitab[4];
static unsigned pg_ioapic_gsi[4], pg_iso_gsi[10], pg_nhitab;
static uint8_t pg_iso_src[10], pg_usb_drhd[PG_MAXUSB], pg_usb_all[PG_MAXUSB];
static const char *pg_where;
static int pg_root_ok;

struct pg_sc { uint8_t kind, unit, stype, b, d, f, sec, sub; };
static struct pg_sc pg_sc[PG_MAXSC];
static unsigned pg_nsc;
static uint8_t pg_dr_all[PG_MAXDR];
static uint16_t pg_dr_seg[PG_MAXDR];
struct pg_usb { uint8_t b, d, f; };
static struct pg_usb pg_usb[PG_MAXUSB];
static uint8_t pg_seen[256];
struct pg_nv { uint8_t b, d, f; };
static struct pg_nv pg_nv[PG_MAXNVME];
static unsigned pg_nnvme;
struct pg_sf { uint8_t b, d, f; };
static struct pg_sf pg_sf[PG_MAXSTOR];
static unsigned pg_nstor;

/* the interrupt-pin byte of the storage rows and the summary line (C9-P3g0e): configuration offset 0x3D. The plant reads 0x3E (the minimum-grant
 * byte) instead, so a cell that compares the pin with the emulator's own listing reds by a differing value (C9-P3g0e A2). */
#ifdef PLANT_P3G0E_PIN_FROM_3E
#define PG_STOR_PIN_OFF 0x3Eu
#else
#define PG_STOR_PIN_OFF 0x3Du
#endif

/* the interrupt-pin byte of the NVMe rows and the summary: configuration offset 0x3D. The plant reads 0x3E (the minimum-grant byte) instead,
 * so a cell that compares the pin with the emulator's own listing reds by a differing value (C9-P3g0d A2). */
#ifdef PLANT_P3G0D_PIN_FROM_3E
#define PG_NVME_PIN_OFF 0x3Eu
#else
#define PG_NVME_PIN_OFF 0x3Du
#endif

/* the loader's memory map, copied while the boot scaffold's identity map is the live one (the form pmm_init reads it in) */
void p3g0c_note_map(const struct mb_info *mbi) {
    pg_nrng = 0; pg_nmap = 0; pg_top = 0; pg_map_valid = 0;
    if (mbi == 0 || !(mbi->flags & MB_FLAG_MMAP)) { return; }
    pg_map_valid = 1;
    uintptr_t a = (uintptr_t)mbi->mmap_addr, e = a + (uintptr_t)mbi->mmap_length;
    while (a + 24u <= e && pg_nmap < 512u) {
        const struct mb_mmap_entry *x = (const struct mb_mmap_entry *)a;
        if (x->size < 20u) { break; }
        pg_nmap++;
        if (x->type == 1u && x->addr + x->len > pg_top) { pg_top = x->addr + x->len; }
        if ((x->type == 3u || x->type == 4u) && pg_nrng < PG_MAXRNG) {
            pg_rng[pg_nrng].base = x->addr; pg_rng[pg_nrng].len = x->len; pg_rng[pg_nrng].type = x->type; pg_nrng++;
        }
        a += (uintptr_t)x->size + 4u;
    }
}

/* ── a bounded row builder: a row that would pass the emitter's 256-byte buffer is flagged, never written ── */
struct pgb { uint8_t buf[256]; uint32_t pos; int over; };

static void pg_c(struct pgb *b, char c) { if (b->pos >= 256u) { b->over = 1; return; } b->buf[b->pos++] = (uint8_t)c; }
static void pg_s(struct pgb *b, const char *s) { while (*s) { pg_c(b, *s++); } }
static void pg_hex(struct pgb *b, uint64_t v) {
    int n = 1; while (n < 16 && (v >> (n * 4))) { n++; }
    pg_s(b, "0x");
    for (int i = n - 1; i >= 0; i--) { pg_c(b, DD_HEX[(v >> (i * 4)) & 0xF]); }
}
static void pg_hexw(struct pgb *b, uint64_t v, int digits) {
    pg_s(b, "0x");
    for (int i = digits - 1; i >= 0; i--) { pg_c(b, DD_HEX[(v >> (i * 4)) & 0xF]); }
}
static void pg_dec(struct pgb *b, uint32_t v) {
    char t[10]; int n = 0;
    if (v == 0) { pg_c(b, '0'); return; }
    while (v) { t[n++] = (char)('0' + v % 10u); v /= 10u; }
    while (n) { pg_c(b, t[--n]); }
}
/* a bus:dev.fn text with no 0x prefix: "00:1f.0" */
static void pg_bdfs(struct pgb *b, unsigned bus, unsigned dev, unsigned fn) {
    pg_c(b, DD_HEX[(bus >> 4) & 0xF]); pg_c(b, DD_HEX[bus & 0xF]); pg_c(b, ':');
    pg_c(b, DD_HEX[(dev >> 4) & 0xF]); pg_c(b, DD_HEX[dev & 0xF]); pg_c(b, '.'); pg_c(b, (char)('0' + (fn & 7u)));
}
static void pg_head(struct pgb *b, const char *device) {
    b->pos = 0; b->over = 0;
    pg_s(b, DD_JSON_HEAD); pg_s(b, device); pg_s(b, "\",\"present\":true");
}
static void pg_key(struct pgb *b, const char *k) { pg_s(b, ",\""); pg_s(b, k); pg_s(b, "\":"); }
static void pg_ks(struct pgb *b, const char *k, const char *v) { pg_key(b, k); pg_c(b, '"'); pg_s(b, v); pg_c(b, '"'); }
static void pg_kd(struct pgb *b, const char *k, uint32_t v) { pg_key(b, k); pg_dec(b, v); }
static void pg_kx(struct pgb *b, const char *k, uint64_t v) { pg_key(b, k); pg_c(b, '"'); pg_hex(b, v); pg_c(b, '"'); }
static void pg_kxw(struct pgb *b, const char *k, uint64_t v, int digits) { pg_key(b, k); pg_c(b, '"'); pg_hexw(b, v, digits); pg_c(b, '"'); }
static void pg_ksig(struct pgb *b, const char *k, const uint8_t *p) {
    pg_key(b, k); pg_c(b, '"'); for (int i = 0; i < 4; i++) { pg_c(b, (char)p[i]); } pg_c(b, '"');
}
static void pg_ksrc(struct pgb *b, const char *src) { pg_ks(b, "source", src); }

static void pg_emit(struct pgb *b, int reached) {
    pg_s(b, "}}");
    pg_rows++;
    if (!reached) { pg_unreached++; }
    if (b->over) { pg_over++; serial_puts("P3G0C: row too long for the emitter's buffer, not written\n"); return; }
    if (pg_record) {
        if (dd_emit_row(b->buf, b->pos)) { pg_ok++; }
    } else {
        serial_puts("DEVICE-DISCOVERY: ");
        for (uint32_t i = 0; i < b->pos; i++) { serial_putc((char)b->buf[i]); }
        serial_puts(" [record=none]\n");
        pg_ok++;
    }
}

static uint32_t pg_le16(const uint8_t *p) { return (uint32_t)p[0] | ((uint32_t)p[1] << 8); }
static uint32_t pg_le32(const uint8_t *p) { return pg_le16(p) | (pg_le16(p + 2) << 16); }
static uint64_t pg_le64(const uint8_t *p) { return (uint64_t)pg_le32(p) | ((uint64_t)pg_le32(p + 4) << 32); }

/* a physical range [phys, phys+len) reached through the direct map, or 0 when it lies above the cap */
static const uint8_t *pg_map(uint64_t phys, uint64_t len) {
    if (len > 0x1000000ull || phys + len > DIRECT_MAP_MAX || phys + len < phys) { return 0; }
    return (const uint8_t *)phys_to_virt(phys);
}
static int pg_sum_ok(const uint8_t *p, uint32_t n) {
    uint8_t s = 0;
    for (uint32_t i = 0; i < n; i++) { s = (uint8_t)(s + p[i]); }
    return s == 0;
}

/* ── PCI configuration space: the 0xCF8/0xCFC mechanism (read-only; net.c's reader is file-static) ── */
static uint32_t pg_cfg(unsigned b, unsigned d, unsigned f, unsigned off) {
    uint32_t a = (1u << 31) | (b << 16) | (d << 11) | (f << 8) | (off & 0xFCu), r;
    __asm__ volatile("outl %0, %1" : : "a"(a), "Nd"((uint16_t)0xCF8));
    __asm__ volatile("inl %1, %0" : "=a"(r) : "Nd"((uint16_t)0xCFC));
    return r;
}
static unsigned pg_cfg8(unsigned b, unsigned d, unsigned f, unsigned off) { return (pg_cfg(b, d, f, off) >> ((off & 3u) * 8)) & 0xFFu; }
static unsigned pg_cfg16(unsigned b, unsigned d, unsigned f, unsigned off) { return (pg_cfg(b, d, f, off) >> ((off & 2u) * 8)) & 0xFFFFu; }

/* ── the translation unit's table (DMAR) ── */
static void pg_dmar_scopes(const uint8_t *p, uint32_t so, uint32_t send, unsigned kind, unsigned unit) {
    while (so + 6u <= send) {
        unsigned stype = p[so], slen = p[so + 1];
        if (slen < 6u || so + slen > send) { break; }
        unsigned sbus = p[so + 5], npath = (slen - 6u) / 2u, b = sbus, d = 0, f = 0;
        struct pgb r;
        pg_head(&r, "fw-dmar-scope");
        pg_ksrc(&r, kind == 1 ? "DMAR+DRHD" : "DMAR+RMRR");
        pg_kd(&r, "unit", unit); pg_kd(&r, "type", stype); pg_kd(&r, "enum", p[so + 4]); pg_kd(&r, "startbus", sbus);
        pg_key(&r, "path"); pg_c(&r, '"');
        for (unsigned i = 0; i < npath; i++) {
            d = p[so + 6 + i * 2]; f = p[so + 7 + i * 2];
            if (i) { pg_c(&r, '/'); }
            pg_c(&r, DD_HEX[(d >> 4) & 0xF]); pg_c(&r, DD_HEX[d & 0xF]); pg_c(&r, '.'); pg_c(&r, (char)('0' + (f & 7u)));
            if (i + 1u < npath) { b = pg_cfg8(b, d, f, 0x19); }
        }
        pg_c(&r, '"');
        unsigned sec = 0, sub = 0;
        if ((stype == 1u || stype == 2u) && npath) {
            pg_key(&r, "bdf"); pg_c(&r, '"'); pg_bdfs(&r, b, d, f); pg_c(&r, '"');
            if (stype == 2u) { sec = pg_cfg8(b, d, f, 0x19); sub = pg_cfg8(b, d, f, 0x1A); pg_kd(&r, "secondary", sec); pg_kd(&r, "subordinate", sub); }
            if (pg_nsc < PG_MAXSC) {
                pg_sc[pg_nsc].kind = (uint8_t)kind; pg_sc[pg_nsc].unit = (uint8_t)unit; pg_sc[pg_nsc].stype = (uint8_t)stype;
                pg_sc[pg_nsc].b = (uint8_t)b; pg_sc[pg_nsc].d = (uint8_t)d; pg_sc[pg_nsc].f = (uint8_t)f;
                pg_sc[pg_nsc].sec = (uint8_t)sec; pg_sc[pg_nsc].sub = (uint8_t)sub; pg_nsc++;
            }
        }
        pg_nscope++;
        pg_emit(&r, 1);
        so += slen;
    }
}

static void pg_dmar_parse(const uint8_t *p, uint32_t len, uint64_t at) {
    struct pgb r;
    uint32_t off = 48u, other = 0;
    pg_ndrhd = 0; pg_nrmrr = 0; pg_nscope = 0;
    /* count the structures first so the table's own row carries them */
    uint32_t nd = 0, nr = 0;
    while (off + 4u <= len) {
        unsigned t = pg_le16(p + off), sl = pg_le16(p + off + 2);
        if (sl < 4u || off + sl > len) { break; }
        if (t == 0u) { nd++; } else if (t == 1u) { nr++; } else { other++; }
        off += sl;
    }
    pg_head(&r, "fw-dmar");
    pg_ksrc(&r, "DMAR"); pg_kx(&r, "at", at); pg_kd(&r, "len", len); pg_kd(&r, "rev", p[8]);
    pg_kd(&r, "host_address_width", (uint32_t)p[36] + 1u); pg_kxw(&r, "flags", p[37], 2);
    pg_kd(&r, "units", nd); pg_kd(&r, "rmrr", nr); pg_kd(&r, "other", other);
    pg_emit(&r, 1);
    off = 48u;
    while (off + 4u <= len) {
        unsigned type = pg_le16(p + off), slen = pg_le16(p + off + 2);
        if (slen < 4u || off + slen > len) { break; }
        if (type == 0u && slen >= 16u) {
            unsigned u = pg_ndrhd;
            pg_head(&r, "fw-dmar-unit");
            pg_ksrc(&r, "DMAR+DRHD"); pg_kd(&r, "unit", u); pg_kd(&r, "segment", pg_le16(p + off + 6));
            pg_kxw(&r, "flags", p[off + 4], 2); pg_kx(&r, "regbase", pg_le64(p + off + 8));
            pg_key(&r, "include_pci_all"); pg_s(&r, (p[off + 4] & 1u) ? "true" : "false");
            pg_emit(&r, 1);
            if (u < 4u) { pg_regbase[u] = pg_le64(p + off + 8); }
            if (u < PG_MAXDR) { pg_dr_all[u] = p[off + 4] & 1u; pg_dr_seg[u] = (uint16_t)pg_le16(p + off + 6); }
            pg_ndrhd++;
            pg_dmar_scopes(p, off + 16u, off + slen, 1, u);
        } else if (type == 1u && slen >= 24u) {
            unsigned u = pg_nrmrr++;
            pg_head(&r, "fw-dmar-rmrr");
            pg_ksrc(&r, "DMAR+RMRR"); pg_kd(&r, "unit", u); pg_kd(&r, "segment", pg_le16(p + off + 6));
            pg_kx(&r, "base", pg_le64(p + off + 8)); pg_kx(&r, "limit", pg_le64(p + off + 16));
            pg_emit(&r, 1);
            pg_dmar_scopes(p, off + 24u, off + slen, 2, u);
        }
        off += slen;
    }
}

/* ── the interrupt table (MADT) ── */
static void pg_madt_parse(const uint8_t *p, uint32_t len, uint64_t at) {
    struct pgb r;
    uint32_t off = 44u, nl = 0, nle = 0, nio = 0, niso = 0, nnmi = 0, nother = 0;
    while (off + 2u <= len) {
        unsigned t = p[off], l = p[off + 1];
        if (l < 2u || off + l > len) { break; }
        if ((t == 0u && l >= 8u)) { nl++; if (pg_le32(p + off + 4) & 1u) { nle++; } }
        else if (t == 9u && l >= 16u) { nl++; if (pg_le32(p + off + 8) & 1u) { nle++; } }
        else if (t == 1u && l >= 12u) { nio++; }
        else if (t == 2u && l >= 10u) { niso++; }
        else if (t == 3u || t == 4u || t == 10u) { nnmi++; }
        else { nother++; }
        off += l;
    }
    pg_nlapic = nl; pg_nioapic = nio; pg_niso = niso;
    pg_head(&r, "fw-madt");
    pg_ksrc(&r, "APIC"); pg_kx(&r, "at", at); pg_kd(&r, "len", len); pg_kxw(&r, "lapic_addr", pg_le32(p + 36), 8);
    pg_kxw(&r, "flags", pg_le32(p + 40), 8);
    pg_emit(&r, 1);
    pg_head(&r, "fw-madt-count");
    pg_ksrc(&r, "APIC"); pg_kd(&r, "lapics", nl); pg_kd(&r, "lapics_on", nle);
    pg_kd(&r, "ioapics", nio); pg_kd(&r, "isos", niso); pg_kd(&r, "nmi", nnmi); pg_kd(&r, "other", nother);
    pg_emit(&r, 1);
    off = 44u;
    unsigned ioi = 0, isi = 0;
    while (off + 2u <= len) {
        unsigned t = p[off], l = p[off + 1];
        if (l < 2u || off + l > len) { break; }
        if (t == 1u && l >= 12u) {
            if (ioi < 4u) { pg_ioapic_addr[ioi] = pg_le32(p + off + 4); pg_ioapic_gsi[ioi] = pg_le32(p + off + 8); }
            ioi++;
            pg_head(&r, "fw-ioapic");
            pg_ksrc(&r, "APIC+IOAPIC"); pg_kd(&r, "id", p[off + 2]); pg_kxw(&r, "addr", pg_le32(p + off + 4), 8); pg_kd(&r, "gsi_base", pg_le32(p + off + 8));
            pg_emit(&r, 1);
        } else if (t == 2u && l >= 10u) {
            if (isi < 10u) { pg_iso_src[isi] = p[off + 3]; pg_iso_gsi[isi] = pg_le32(p + off + 4); }
            isi++;
            pg_head(&r, "fw-iso");
            pg_ksrc(&r, "APIC+ISO"); pg_kd(&r, "bus", p[off + 2]); pg_kd(&r, "source_irq", p[off + 3]);
            pg_kd(&r, "gsi", pg_le32(p + off + 4)); pg_kxw(&r, "flags", pg_le16(p + off + 8), 4);
            pg_emit(&r, 1);
        }
        off += l;
    }
}

/* ── the PCI walk: every bus the bridges lead to ── */
/* ── the capability list and the translation-unit match of one PCI function, SHARED by the xHCI's rows and the NVMe's (C9-P3g0d: one
 * walker, so the two row kinds read capabilities the same way). Configuration-space reads only. ── */
static void pg_caps_field(struct pgb *r, unsigned b, unsigned d, unsigned f) {
    pg_key(r, "caps"); pg_c(r, '"');
    if (pg_cfg16(b, d, f, 0x06) & 0x10u) {
        unsigned ptr = pg_cfg8(b, d, f, 0x34) & 0xFCu, guard = 0;
        while (ptr >= 0x40u && guard++ < 12u) {
            unsigned id = pg_cfg8(b, d, f, ptr);
            pg_c(r, DD_HEX[(id >> 4) & 0xF]); pg_c(r, DD_HEX[id & 0xF]); pg_c(r, '@');
            pg_c(r, DD_HEX[(ptr >> 4) & 0xF]); pg_c(r, DD_HEX[ptr & 0xF]); pg_c(r, ' ');
            ptr = pg_cfg8(b, d, f, ptr + 1u) & 0xFCu;
        }
    } else {
        pg_s(r, "none");
    }
    pg_c(r, '"');
}
/* which translation unit's scope names this function (DRHD endpoint match, or a unit that covers every device on its segment); `drhd` and
 * `all` (either may be 0) collect the matched units for the summary */
static void pg_dmar_field(struct pgb *r, unsigned b, unsigned d, unsigned f, uint8_t *drhd, uint8_t *all) {
    pg_key(r, "dmar"); pg_c(r, '"');
    int any = 0;
    for (unsigned s = 0; s < pg_nsc; s++) {
        int hit = 0;
        if (pg_sc[s].stype == 1u && pg_sc[s].b == b && pg_sc[s].d == d && pg_sc[s].f == f) { hit = 1; }
        if (pg_sc[s].stype == 2u && b >= pg_sc[s].sec && b <= pg_sc[s].sub) { hit = 1; }
        if (hit) { pg_s(r, pg_sc[s].kind == 1u ? "drhd" : "rmrr"); pg_dec(r, pg_sc[s].unit); pg_c(r, ' '); any = 1;
                   if (pg_sc[s].kind == 1u && pg_sc[s].unit < 8u && drhd) { *drhd = (uint8_t)(*drhd | (1u << pg_sc[s].unit)); } }
    }
    for (unsigned u = 0; u < pg_ndrhd && u < PG_MAXDR; u++) {
        if (pg_dr_all[u] && pg_dr_seg[u] == 0) { pg_s(r, "drhd"); pg_dec(r, u); pg_s(r, "(all) "); any = 1; if (all) { *all = 1; } }
    }
    if (!any) { pg_s(r, "none"); }
    pg_c(r, '"');
}

static void pg_xhci(unsigned idx, unsigned b, unsigned d, unsigned f) {
    struct pgb r;
    pg_head(&r, "pci-xhci");
    pg_ksrc(&r, "pci-config");
    pg_key(&r, "bdf"); pg_c(&r, '"'); pg_bdfs(&r, b, d, f); pg_c(&r, '"');
    pg_kxw(&r, "progif", pg_cfg8(b, d, f, 0x09), 2); pg_kxw(&r, "command", pg_cfg16(b, d, f, 0x04), 4);
    pg_kxw(&r, "status", pg_cfg16(b, d, f, 0x06), 4);
    pg_kxw(&r, "int_line", pg_cfg8(b, d, f, 0x3C), 2); pg_kxw(&r, "int_pin", pg_cfg8(b, d, f, 0x3D), 2);
    pg_emit(&r, 1);
    pg_head(&r, "pci-xhci-bar");
    pg_ksrc(&r, "pci-config");
    pg_key(&r, "bdf"); pg_c(&r, '"'); pg_bdfs(&r, b, d, f); pg_c(&r, '"');
    uint32_t bar0 = pg_cfg(b, d, f, 0x10), bar1 = pg_cfg(b, d, f, 0x14);
    pg_kxw(&r, "bar0", bar0, 8); pg_kxw(&r, "bar1", bar1, 8);
    if (((bar0 >> 1) & 3u) == 2u) { pg_kx(&r, "bar0_64", (((uint64_t)bar1 << 32) | bar0) & ~0xFull); }
    pg_emit(&r, 1);
    pg_head(&r, "pci-xhci-caps");
    pg_ksrc(&r, "pci-config");
    pg_key(&r, "bdf"); pg_c(&r, '"'); pg_bdfs(&r, b, d, f); pg_c(&r, '"');
    pg_caps_field(&r, b, d, f);
    pg_dmar_field(&r, b, d, f, idx < PG_MAXUSB ? &pg_usb_drhd[idx] : 0, idx < PG_MAXUSB ? &pg_usb_all[idx] : 0);
    pg_emit(&r, 1);
}

/* C9-P3g0d: an NVMe storage controller (class 0x010802): the same three rows, the same field names as the xHCI's, so one reader reads both.
 * Nothing is read from the device's memory registers (the body has no mapping for it): configuration space only. */
static void pg_nvme(unsigned b, unsigned d, unsigned f) {
    struct pgb r;
    pg_head(&r, "pci-nvme");
    pg_ksrc(&r, "pci-config");
    pg_key(&r, "bdf"); pg_c(&r, '"'); pg_bdfs(&r, b, d, f); pg_c(&r, '"');
    pg_kxw(&r, "progif", pg_cfg8(b, d, f, 0x09), 2); pg_kxw(&r, "command", pg_cfg16(b, d, f, 0x04), 4);
    pg_kxw(&r, "status", pg_cfg16(b, d, f, 0x06), 4);
    pg_kxw(&r, "int_line", pg_cfg8(b, d, f, 0x3C), 2); pg_kxw(&r, "int_pin", pg_cfg8(b, d, f, PG_NVME_PIN_OFF), 2);
    pg_emit(&r, 1);
    pg_head(&r, "pci-nvme-bar");
    pg_ksrc(&r, "pci-config");
    pg_key(&r, "bdf"); pg_c(&r, '"'); pg_bdfs(&r, b, d, f); pg_c(&r, '"');
    uint32_t bar0 = pg_cfg(b, d, f, 0x10), bar1 = pg_cfg(b, d, f, 0x14);
    pg_kxw(&r, "bar0", bar0, 8); pg_kxw(&r, "bar1", bar1, 8);
    if (((bar0 >> 1) & 3u) == 2u) { pg_kx(&r, "bar0_64", (((uint64_t)bar1 << 32) | bar0) & ~0xFull); }
    pg_emit(&r, 1);
    pg_head(&r, "pci-nvme-caps");
    pg_ksrc(&r, "pci-config");
    pg_key(&r, "bdf"); pg_c(&r, '"'); pg_bdfs(&r, b, d, f); pg_c(&r, '"');
    pg_caps_field(&r, b, d, f);
    pg_dmar_field(&r, b, d, f, 0, 0);
    pg_emit(&r, 1);
}

/* C9-P3g0e: any OTHER mass-storage controller (class 0x01, not 0x010802): SATA/AHCI, IDE, SCSI, RAID. Two rows with the field names the xHCI's and the NVMe's rows
 * use (the capability and translation-unit fields are the SAME two functions): `pci-stor` and `pci-stor-caps`. Configuration space only: the controller's memory
 * registers (AHCI's ABAR, the IDE bus-master BAR) are not read, the body has no mapping for them. */
static void pg_stor(unsigned b, unsigned d, unsigned f) {
    struct pgb r;
    pg_head(&r, "pci-stor");
    pg_ksrc(&r, "pci-config");
    pg_key(&r, "bdf"); pg_c(&r, '"'); pg_bdfs(&r, b, d, f); pg_c(&r, '"');
    pg_kxw(&r, "class", pg_cfg(b, d, f, 8) >> 8, 6); pg_kxw(&r, "command", pg_cfg16(b, d, f, 0x04), 4);
    pg_kxw(&r, "status", pg_cfg16(b, d, f, 0x06), 4);
    pg_kxw(&r, "int_line", pg_cfg8(b, d, f, 0x3C), 2); pg_kxw(&r, "int_pin", pg_cfg8(b, d, f, PG_STOR_PIN_OFF), 2);
    pg_emit(&r, 1);
    pg_head(&r, "pci-stor-caps");
    pg_ksrc(&r, "pci-config");
    pg_key(&r, "bdf"); pg_c(&r, '"'); pg_bdfs(&r, b, d, f); pg_c(&r, '"');
    pg_caps_field(&r, b, d, f);
    pg_dmar_field(&r, b, d, f, 0, 0);
    pg_emit(&r, 1);
}

static void pg_walk(unsigned b, unsigned depth) {
    pg_seen[b] = 1; pg_nbus++;
    for (unsigned d = 0; d < 32u; d++) {
        for (unsigned f = 0; f < 8u; f++) {
            uint32_t v = pg_cfg(b, d, f, 0);
            if ((v & 0xFFFFu) == 0xFFFFu) { if (f == 0) { break; } continue; }
            uint32_t cls = pg_cfg(b, d, f, 8);
            unsigned hdr = pg_cfg8(b, d, f, 0x0E), c3 = cls >> 24, c2 = (cls >> 16) & 0xFFu;
            int bridge = ((hdr & 0x7Fu) == 1u && c3 == 0x06u && c2 == 0x04u);
            pg_nfn++;
            if (pg_nfn <= PG_MAXFN) {
                struct pgb r;
                pg_head(&r, "pci-fn");
                pg_ksrc(&r, "pci-config");
                pg_key(&r, "bdf"); pg_c(&r, '"'); pg_bdfs(&r, b, d, f); pg_c(&r, '"');
                pg_kxw(&r, "vendor", v & 0xFFFFu, 4); pg_kxw(&r, "product", v >> 16, 4); pg_kxw(&r, "class", cls >> 8, 6);
                pg_kxw(&r, "hdr", hdr, 2);
                if (bridge) { pg_kd(&r, "primary", pg_cfg8(b, d, f, 0x18)); pg_kd(&r, "secondary", pg_cfg8(b, d, f, 0x19)); pg_kd(&r, "subordinate", pg_cfg8(b, d, f, 0x1A)); }
                pg_emit(&r, 1);
            }
            if (bridge) { pg_nbridge++; }
            if (c3 == 0x0Cu && c2 == 0x03u && ((cls >> 8) & 0xFFu) == 0x30u) {   /* serial bus / USB / progif 0x30 = xHCI */
                if (pg_nusb < PG_MAXUSB) { pg_usb[pg_nusb].b = (uint8_t)b; pg_usb[pg_nusb].d = (uint8_t)d; pg_usb[pg_nusb].f = (uint8_t)f; }
                pg_nusb++;
            }
#ifndef PLANT_P3G0D_NO_NVME_BRANCH
            if ((cls >> 8) == 0x010802u) {   /* mass storage / NVM subclass / NVM Express interface: C9-P3g0d */
                if (pg_nnvme < PG_MAXNVME) { pg_nv[pg_nnvme].b = (uint8_t)b; pg_nv[pg_nnvme].d = (uint8_t)d; pg_nv[pg_nnvme].f = (uint8_t)f; }
                pg_nnvme++;
            }
#endif
#ifndef PLANT_P3G0E_NO_STOR_BRANCH
            if (c3 == 0x01u && (cls >> 8) != 0x010802u) {   /* mass storage, any subclass but NVM Express (its own rows above): C9-P3g0e */
                if (pg_nstor < PG_MAXSTOR) { pg_sf[pg_nstor].b = (uint8_t)b; pg_sf[pg_nstor].d = (uint8_t)d; pg_sf[pg_nstor].f = (uint8_t)f; }
                pg_nstor++;
            }
#endif
            if (c3 == 0x06u && c2 == 0x01u && (v & 0xFFFFu) == 0x8086u) {   /* an ISA/LPC bridge: the chipset's route bytes, raw */
                struct pgb r;
                pg_head(&r, "pci-pirq");
                pg_ksrc(&r, "pci-config");
                pg_key(&r, "bdf"); pg_c(&r, '"'); pg_bdfs(&r, b, d, f); pg_c(&r, '"');
                pg_kxw(&r, "cfg60", pg_cfg(b, d, f, 0x60), 8); pg_kxw(&r, "cfg68", pg_cfg(b, d, f, 0x68), 8);
                pg_emit(&r, 1);
            }
#ifndef PLANT_P3G0C_BUS0_ONLY
            if (bridge) {
                unsigned sec = pg_cfg8(b, d, f, 0x19);
                if (sec > b && depth < 8u && !pg_seen[sec]) { pg_walk(sec, depth + 1u); }
            }
#endif
            if (f == 0 && !(hdr & 0x80u)) { break; }
        }
    }
}

/* ── C9-P3g0f: the message-signalled-interrupt capabilities' OWN REGISTERS, read from configuration space (the same port reads the walk
 * above makes; no register window, no mapping). For each described function (the xHCI, NVMe and storage functions, in that order) one
 * `pci-msi` row per capability id 0x05 (MSI) or 0x11 (MSI-X) the function lists: its offset, its 16-bit control word and, for MSI-X, the two
 * locator dwords at +4 and +8, all RAW (the low three bits of a locator are the BAR index): nothing is decoded in the row, so the row cannot
 * disagree with the hardware; the close's reading table decodes it. The list is walked with the same bound as pg_caps_field (12 entries). ── */
#define PG_ID_MSI        0x05u
#define PG_MSI_SHOWN     4u      /* the summary shows at most this many functions, then a count */
#ifdef PLANT_P3G0F_CONTROL_FROM_PLUS4
#define PG_MSI_CTL_OFF   4u      /* the plant reads the word at +4 (the MSI address / the MSI-X table locator) instead of the control word at +2 */
#else
#define PG_MSI_CTL_OFF   2u
#endif
#ifdef PLANT_P3G0F_NO_MSIX_BRANCH
#define PG_ID_MSIX       0xFFu   /* the plant looks for an id no function lists, so the MSI-X branch of the rows and of the summary never runs */
#else
#define PG_ID_MSIX       0x11u
#endif

/* the offset of the first capability with this id in a function's list, 0 when there is none (or no list); bound 12 as pg_caps_field's */
static unsigned pg_capfind(unsigned b, unsigned d, unsigned f, unsigned id) {
    if (!(pg_cfg16(b, d, f, 0x06) & 0x10u)) { return 0; }
    unsigned ptr = pg_cfg8(b, d, f, 0x34) & 0xFCu, guard = 0;
    while (ptr >= 0x40u && guard++ < 12u) {
        if (pg_cfg8(b, d, f, ptr) == id) { return ptr; }
        ptr = pg_cfg8(b, d, f, ptr + 1u) & 0xFCu;
    }
    return 0;
}
/* the MSI-X capability is 12 bytes: its two locator dwords are read only when they lie inside the 256-byte configuration space (offset+8 would wrap) */
static int pg_msix_locators_inside(unsigned ptr) { return ptr + 12u <= 0x100u; }

/* the i-th described function of family k (0 = xHCI, 1 = NVMe, 2 = other storage): the same functions that have rows, in the order the controller lines print */
static int pg_msi_fn(unsigned k, unsigned i, unsigned *b, unsigned *d, unsigned *f) {
    if (k == 0u && i < pg_nusb && i < PG_MAXUSB) { *b = pg_usb[i].b; *d = pg_usb[i].d; *f = pg_usb[i].f; return 1; }
    if (k == 1u && i < pg_nnvme && i < PG_MAXNVME) { *b = pg_nv[i].b; *d = pg_nv[i].d; *f = pg_nv[i].f; return 1; }
    if (k == 2u && i < pg_nstor && i < PG_MAXSTOR) { *b = pg_sf[i].b; *d = pg_sf[i].d; *f = pg_sf[i].f; return 1; }
    return 0;
}

static void pg_msi(unsigned b, unsigned d, unsigned f) {
    if (!(pg_cfg16(b, d, f, 0x06) & 0x10u)) { return; }
    unsigned ptr = pg_cfg8(b, d, f, 0x34) & 0xFCu, guard = 0;
    while (ptr >= 0x40u && guard++ < 12u) {
        unsigned id = pg_cfg8(b, d, f, ptr);
        if (id == PG_ID_MSI || id == PG_ID_MSIX) {
            struct pgb r;
            pg_head(&r, "pci-msi");
            pg_ksrc(&r, "pci-config");
            pg_key(&r, "bdf"); pg_c(&r, '"'); pg_bdfs(&r, b, d, f); pg_c(&r, '"');
            pg_kxw(&r, "capid", id, 2);   /* the capability's raw identifier byte (0x05, 0x11), never a label: the payload's own `kind` key is the device-discovery marker */
            pg_kxw(&r, "ptr", ptr, 2); pg_kxw(&r, "control", pg_cfg16(b, d, f, ptr + PG_MSI_CTL_OFF), 4);
            if (id == PG_ID_MSIX && pg_msix_locators_inside(ptr)) { pg_kxw(&r, "tbl", pg_cfg(b, d, f, ptr + 4u), 8); pg_kxw(&r, "pba", pg_cfg(b, d, f, ptr + 8u), 8); }
            pg_emit(&r, 1);
        }
        ptr = pg_cfg8(b, d, f, ptr + 1u) & 0xFCu;
    }
}

/* ── C9-P3g0g: THE TRANSLATION UNITS' STATUS AND THE USB CONTROLLERS' LEGACY-SUPPORT OWNERSHIP, read from the devices' own memory registers, BY LOADS ONLY
 * (archi's ruling, board :7376 point 1: the class is exactly these two; the body's uncached reach is C9-P3i's vmm_map_device; no store on any path; every register named
 * below carries its offset and its read-innocence in the unit's close; the rows are RAW and undecoded, the reading table decodes them).
 *   each translation unit the DMAR table named (pg_regbase, at most four), ONE page: VER 0x00 (32 bits), CAP 0x08 (64), ECAP 0x10 (64), GSTS 0x1C (32), RTADDR 0x20 (64),
 *     IRTA 0xB8 (64). NOT READ: FSTS 0x34, every fault-recording register, the invalidation and queue registers, anything after 0xBF.
 *   each xHCI the scan described (pg_usb, at most four), BAR0 mapped at most 0x4000 bytes: HCCPARAMS1 (offset 0x10, 32 bits) and the extended-capability list it points to
 *     (xECP, bits 31:16, in dwords from BAR0; each header: id bits 7:0, next in dwords RELATIVE to this header bits 15:8), at most 16 headers and never past the mapped
 *     bytes; for the header whose id is 1 (USB Legacy Support) that header dword is USBLEGSUP itself. NOT READ: USBLEGCTLSTS (the dword after USBLEGSUP: its status bits
 *     clear on write), every operational and runtime register.
 * The walks are written as PURE functions over a reader callback between the PG-PURE markers, so a host test compiles that span and drives it over crafted bytes and
 * records every offset it asks for. ── */
/* PG-PURE:BEGIN — the register walks, pure: no body symbol, no memory access but through the callback (the host test compiles THIS span with the host's compiler). */
#define PG_DM_VER      0x00u
#define PG_DM_CAP      0x08u
#define PG_DM_ECAP     0x10u
#ifdef PLANT_P3G0G_GSTS_FROM_20
#define PG_DM_GSTS     0x20u   /* the plan's named plant: GSTS from the RTADDR offset */
#elif defined(PLANT_P3G0G_GSTS_FROM_VER)
#define PG_DM_GSTS     0x00u   /* the plant that can fail in the lab: GSTS from the VER offset (VER reads 0x10, GSTS reads 0 at power-on) */
#else
#define PG_DM_GSTS     0x1Cu
#endif
#define PG_DM_RTADDR   0x20u
#define PG_DM_IRTA     0xB8u
#define PG_DM_BYTES    0x1000u   /* the one page mapped per unit */
#define PG_XH_HCC1     0x10u
#define PG_XH_BYTES    0x4000u   /* the most mapped per xHCI */
#define PG_XH_BYTES_S  0x1000u   /* the smaller window tried when the body's own box already holds the controller's first page */
#define PG_XH_MAXHDR   16u
#define PG_ID_LEGSUP   0x01u
typedef uint64_t (*pg_rd_t)(void *ctx, uint32_t off, unsigned width);   /* width 4 or 8: one aligned load of the device's register */

struct pg_dmst { uint32_t ver, gsts; uint64_t cap, ecap, rtaddr, irta; };
static void pg_dmar_read(pg_rd_t rd, void *ctx, struct pg_dmst *o) {
    o->ver    = (uint32_t)rd(ctx, PG_DM_VER, 4u);
    o->cap    = rd(ctx, PG_DM_CAP, 8u);
    o->ecap   = rd(ctx, PG_DM_ECAP, 8u);
    o->gsts   = (uint32_t)rd(ctx, PG_DM_GSTS, 4u);
    o->rtaddr = rd(ctx, PG_DM_RTADDR, 8u);
    o->irta   = rd(ctx, PG_DM_IRTA, 8u);
}

struct pg_xw { uint32_t hcc1, n, legsup; uint8_t allones, truncated, have; uint8_t id[PG_XH_MAXHDR]; uint32_t off[PG_XH_MAXHDR]; };
/* walk the extended-capability list of an xHCI whose first `len` bytes (at least 0x14) the reader can load. The only offsets ever asked for are 0x10 and the header
 * dwords the list itself names, each only when the whole dword lies inside `len`. `next` is relative and in dwords, so every step moves strictly forward: the list
 * cannot loop, and the 16-header bound ends a list that merely goes on. */
static void pg_xwalk(pg_rd_t rd, void *ctx, uint32_t len, struct pg_xw *w) {
    w->hcc1 = 0; w->n = 0; w->legsup = 0; w->allones = 0; w->truncated = 0; w->have = 0;
    if (len < PG_XH_HCC1 + 4u) { w->truncated = 1; return; }
    w->hcc1 = (uint32_t)rd(ctx, PG_XH_HCC1, 4u);
    if (w->hcc1 == 0xFFFFFFFFu) { w->allones = 1; return; }
    uint32_t xecp = w->hcc1 >> 16;
#ifdef PLANT_P3G0G_WALK_IN_BYTES
    uint32_t off = xecp;           /* the plant: the pointer taken as bytes, not dwords */
#else
    uint32_t off = xecp * 4u;
#endif
    if (xecp == 0u) { return; }    /* no extended capabilities: a complete, empty list */
    for (;;) {
        if (w->n >= PG_XH_MAXHDR) { w->truncated = 1; return; }
        if (off + 4u > len || off + 4u < off) { w->truncated = 1; return; }
        uint32_t dw = (uint32_t)rd(ctx, off, 4u);
        uint32_t id = dw & 0xFFu, nxt = (dw >> 8) & 0xFFu;
        w->id[w->n] = (uint8_t)id; w->off[w->n] = off; w->n++;
        if (id == PG_ID_LEGSUP && !w->have) { w->have = 1; w->legsup = dw; }   /* the header dword IS USBLEGSUP */
        if (nxt == 0u) { return; }
#ifdef PLANT_P3G0G_WALK_IN_BYTES
        off += nxt;
#else
        off += nxt * 4u;
#endif
    }
}
/* how many WHOLE `id@offset ` pairs of an extended-capability list a row can carry, the row being `pos` bytes long when the list starts (inside its opening quote): each pair is two id digits, `@`, the
 * offset in minimal hex of at least two digits, a space; what must still follow the list is the closing quote, `,"walk":"complete"` (19) or `,"walk":"truncated"` (20), `,"usblegsup":"0x........"` (25)
 * when the walk found it, and `}}`; a list that is cut also needs room for its closing `...`. `walk` and `usblegsup` are therefore never cut: the list gives way first. */
static uint32_t pg_pair_len(uint32_t off) {
    uint32_t od = 2u;
    while (od < 8u && (off >> (od * 4u))) { od++; }
    return 2u + 1u + od + 1u;
}
static uint32_t pg_cut_pairs(uint32_t pos, const uint32_t *offs, uint32_t n, int truncated, int have) {
    uint32_t tail = 1u + (truncated ? 20u : 19u) + (have ? 25u : 0u) + 2u, k = 0;
    for (; k < n; k++) {
        uint32_t l = pg_pair_len(offs[k]);
        uint32_t need = tail + ((k + 1u == n) ? 0u : 3u);        /* the last pair of the list needs no `...` after it */
        if (pos + l + need > 256u) { break; }
        pos += l;
    }
    return k;
}
/* ── C9-P3g0h: THE LIST'S START IS READ WHERE THE CONTROLLER ITSELF NAMES IT (planning/exec/C9-P3g0h-..., RE-MINT 1; archi :7467, :7470, :7483).
 * HCCPARAMS1 is read inside window one (the 0x4000 bytes, or the 0x1000 the box leaves). If the chain's start s = xECP x 4 lies inside window one, NOTHING CHANGES. Otherwise the
 * body maps the DISJOINT EXTENSION [first_len, end) of the same BAR through the same map call as window one (vmm_map_device refuses any range that overlaps a registered range other
 * than an exact repeat, and nothing unmaps, so a larger window at the same base cannot be made): end = s + 15 x 0x3FC + 4 (the most the sixteen headers can ask for), rounded up to a
 * page, and never past the cap, the distance from this BAR's base to the next higher memory BAR among the scan's own rows (no higher BAR in the rows: the derived end is its own cap).
 * A derived end past the cap is not mapped; the walk then ends `truncated`, with the reach saying why. The reader picks window one or window two by offset. Loads only; the only
 * offsets ever asked for are 0x10 and the header dwords the list names, each wholly inside one of the two windows. These are `static inline`: a span that a host driver compiles
 * without calling them must not warn. ── */
#define PG_XH_HDRSTEP  0x3FCu    /* the most one header can move the walk: 255 dwords */
#define PG_XH_SCEN_LEN 0x20u     /* the lab scenario's window one, as handed to the walk (the mapping itself stays what it was) */
struct pg_win2 { pg_rd_t rd1, rd2; void *c1, *c2; uint32_t len1, len2; };
static inline uint64_t pg_win2_rd(void *ctx, uint32_t off, unsigned width) {
    const struct pg_win2 *w = (const struct pg_win2 *)ctx;
    if (off < w->len1 && width <= w->len1 - off) { return w->rd1(w->c1, off, width); }
    if (off >= w->len1 && off - w->len1 < w->len2 && width <= w->len2 - (off - w->len1)) { return w->rd2(w->c2, off - w->len1, width); }
    return ~0ull;
}
/* the cap: the distance from `base` to the nearest memory BAR base above it among `bars`; 0 when no BAR in the rows lies above (then the derived end is its own cap) */
static inline uint64_t pg_cap_of(uint64_t base, const uint64_t *bars, unsigned n) {
    uint64_t best = 0;
    for (unsigned k = 0; k < n; k++) {
        if (bars[k] > base && (best == 0u || bars[k] - base < best)) { best = bars[k] - base; }
    }
    return best;
}
/* the bytes (from BAR0) the walk may need, or 0 when window one holds the list's start or no list exists; *over is 1 when the derived end lies past `cap` (nothing is to be mapped) */
static inline uint32_t pg_xwin_need(uint32_t hcc1, uint32_t first_len, uint64_t cap, int *over) {
    uint32_t xecp = hcc1 >> 16, s, end;
    *over = 0;
    if (xecp == 0u) { return 0u; }
#ifdef PLANT_P3G0H_XECP_IN_BYTES
    s = xecp;                      /* the plant: the pointer taken as bytes, not dwords */
#else
    s = xecp * 4u;
#endif
    if (s + 4u <= first_len) { return 0u; }
    end = s + (PG_XH_MAXHDR - 1u) * PG_XH_HDRSTEP + 4u;
    end = (end + 0xFFFu) & ~0xFFFu;
#ifdef PLANT_P3G0H_NO_CAP
    (void)cap;                     /* the plant: no ceiling */
#else
    if (cap != 0u && (uint64_t)end > cap) { *over = 1; return 0u; }
#endif
#ifdef PLANT_P3G0H_NO_WIDEN
    return 0u;                     /* the control: the widening disabled, so the scenario prints `truncated` */
#else
    return end;
#endif
}
/* where the extension starts: exactly where window one ends. The plant asks for a range that overlaps window one, which the body's device map refuses */
static inline uint32_t pg_xext_start(uint32_t first_len) {
#ifdef PLANT_P3G0H_EXT_OVERLAPS
    return first_len - 0x1000u;
#else
    return first_len;
#endif
}
typedef int (*pg_ext_t)(void *ectx, uint32_t start, uint32_t len, pg_rd_t *rd, void **rctx);   /* map [start, start+len) of the BAR; 1 and its reader, or 0 */
/* the whole read of one xHCI's list. Returns 0 window one held the list's start (or no list, or all-ones), 1 the extension was mapped and walked, 2 the derived end is past the cap
 * (not mapped), 3 the extension could not be mapped. For 2 and 3 the walk is window one's: `truncated`. */
static inline int pg_xlegsup(pg_rd_t rd, void *ctx, uint32_t wlen, uint64_t cap, pg_ext_t ext, void *ectx, struct pg_xw *w) {
    int over = 0; uint32_t need, start; struct pg_win2 W; pg_rd_t rd2 = 0; void *c2 = 0;
    pg_xwalk(rd, ctx, wlen, w);
    if (w->allones) { return 0; }
    need = pg_xwin_need(w->hcc1, wlen, cap, &over);
    if (over) { return 2; }
    if (need == 0u) { return 0; }
    start = pg_xext_start(wlen);
    if (!ext(ectx, start, need - start, &rd2, &c2)) { return 3; }
    W.rd1 = rd; W.c1 = ctx; W.len1 = wlen; W.rd2 = rd2; W.c2 = c2; W.len2 = need - wlen;
    pg_xwalk(pg_win2_rd, &W, need, w);
    return 1;
}
/* PG-PURE:END */

/* the loads themselves: a window of `len` mapped bytes at `va`; a request past the window is never made (the walks check first) and answers all-ones here as a second wall */
struct pg_mmio { uintptr_t va; uint32_t len; };
static uint64_t pg_mmio_rd(void *ctx, uint32_t off, unsigned width) {
    const struct pg_mmio *m = (const struct pg_mmio *)ctx;
    if (off + width > m->len) { return ~0ull; }
    if (width == 8u) { return *(volatile const uint64_t *)(m->va + off); }
    return *(volatile const uint32_t *)(m->va + off);
}

/* the reach: 1 `direct` (the window lies under the direct map's cap), 2 `device` (C9-P3i's uncached reach), 0 not reached with *how the reason; *soft is set when a smaller
 * window might still be reachable (the body's own box already holds the page with another length: vmm_map_device refuses an overlap that is not an exact repeat) */
static int pg_mmio_reach(uint64_t phys, uint32_t len, const char **how, uintptr_t *va, int *soft) {
    *soft = 0; *va = 0;
    if (phys == 0) { *how = "base-zero"; return 0; }
    if (phys & 0xFFFull) { *how = "base-not-page-aligned"; return 0; }
    if (phys + len < phys) { *how = "range-wraps-64-bits"; return 0; }
    if (phys + len <= DIRECT_MAP_MAX) { *how = "direct"; *va = (uintptr_t)phys_to_virt(phys); return 1; }
    if (phys < DIRECT_MAP_MAX) { *how = "straddles-the-direct-map-cap"; *soft = 1; return 0; }
    uint64_t v = vmm_map_device(phys, len, DEV_UC);
    if (v == 0) { *how = "refused-by-vmm_map_device-see-the-DEVMAP-line"; *soft = 1; return 0; }
    *how = "device"; *va = (uintptr_t)v; return 2;
}

/* C9-P3g0h: the extension's map. Window two is a SECOND range, [BAR0 + start, + len), disjoint from window one, made by the same reach (pg_mmio_reach, so the same one lexical
 * vmm_map_device call: the guards' count of two stays). Under SCENARIO_P3G0H_WINDOW_ONE_0X20 (the lab's stand-in: the chain of the lab's xHCI starts at byte 0x20, inside every window)
 * the walk is handed 0x20 bytes as window one while the mapping stays what it was, and the extension's bytes are read through that mapping: NO second map, said as a cap. */
struct pg_extctx { uint64_t base; uintptr_t va1; uint32_t mapped1; struct pg_mmio m2; const char *how2; };
static int pg_ext_map(void *ectx, uint32_t start, uint32_t len, pg_rd_t *rd, void **rctx) {
    struct pg_extctx *x = (struct pg_extctx *)ectx;
#ifdef SCENARIO_P3G0H_WINDOW_ONE_0X20
    serial_puts("P3G0H-SCENARIO: extension start=0x"); serial_puthex32(start); serial_puts(" len=0x"); serial_puthex32(len); serial_puts(" read through the mapped first window, no second map\n");
    if (start >= x->mapped1) { x->how2 = "ext-not-mapped"; return 0; }
    x->m2.va = x->va1 + start; x->m2.len = x->mapped1 - start;
#else
    uintptr_t va2 = 0; int soft2 = 0; const char *h = "unread";
    if (!pg_mmio_reach(x->base + start, len, &h, &va2, &soft2)) { x->how2 = "ext-not-mapped"; return 0; }
    x->m2.va = va2; x->m2.len = len;
#endif
    *rd = pg_mmio_rd; *rctx = &x->m2;
    return 1;
}
/* the memory BAR0 of one described function, as its pci-xhci-bar / pci-nvme-bar row prints it (32-bit, or 64-bit with BAR1); 0 for an I/O BAR, a type this scan does not read, or no base */
static int pg_bar0_mem(unsigned b, unsigned d, unsigned f, uint64_t *base) {
    uint32_t bar0 = pg_cfg(b, d, f, 0x10), bar1 = pg_cfg(b, d, f, 0x14); unsigned bt = (bar0 >> 1) & 3u;
    if ((bar0 & 1u) || bt == 1u || bt == 3u) { return 0; }
    *base = (bt == 2u) ? ((((uint64_t)bar1 << 32) | bar0) & ~0xFull) : (bar0 & ~0xFull);
    return *base != 0;
}
/* every memory BAR the scan's own rows printed: the xHCI and NVMe functions' BAR0 (the only rows that print a BAR); the cap reads these and nothing else */
static unsigned pg_bar_rows(uint64_t *bars) {
    unsigned n = 0; uint64_t v = 0;
    for (unsigned i = 0; i < pg_nusb && i < PG_MAXUSB; i++) { if (pg_bar0_mem(pg_usb[i].b, pg_usb[i].d, pg_usb[i].f, &v)) { bars[n++] = v; } }
    for (unsigned i = 0; i < pg_nnvme && i < PG_MAXNVME; i++) { if (pg_bar0_mem(pg_nv[i].b, pg_nv[i].d, pg_nv[i].f, &v)) { bars[n++] = v; } }
    return n;
}

/* what the scan keeps for the summary: one slot per unit and per xHCI (at most four of each) */
static struct pg_dmst pg_dm[4];
static uint8_t pg_dm_state[4];            /* 0 not read, 1 read, 2 the unit's registers read all-ones */
static struct pg_xw pg_lg[4];
static uint8_t pg_lg_state[4];            /* 0 not read, 1 walked, 2 the controller's capability registers read all-ones */

/* TWO rows per translation unit the table named (at most four), so the decisive one is never dropped as too long (RE-MINT 1; the single nine-field row measured 242 bytes in the lab,
 * 256 at plausible real values and 301 at all-digit values, where the emitter drops a row): `fw-dmar-status` (unit, regbase, reach, ver, cap, ecap: at most 235 bytes at any value a
 * register can hold) and `fw-dmar-gsts` (unit, gsts, rtaddr, irta: at most 181). Registers are raw, minimal hex. A unit whose page could not be reached prints the first row alone, its
 * `reach` the reason; a unit whose registers read all-ones prints the first row alone with `reach` reads-all-ones (the page is not a unit's). */
static void pg_dmar_status(void) {
    for (unsigned u = 0; u < pg_ndrhd && u < 4u; u++) {
        struct pgb r; struct pg_mmio m; const char *how = "unread"; uintptr_t va; int soft;
        uint64_t base = pg_regbase[u];
#ifdef PLANT_P3G0G_UNIT_WRONG_BASE
        uint64_t rbase = base + 0x1000ull;     /* the plant: the page after the unit's */
#else
        uint64_t rbase = base;
#endif
        pg_dm_state[u] = 0;
        if (pg_mmio_reach(rbase, PG_DM_BYTES, &how, &va, &soft)) {
            m.va = va; m.len = PG_DM_BYTES;
            pg_dmar_read(pg_mmio_rd, &m, &pg_dm[u]);
            pg_dm_state[u] = (pg_dm[u].cap == ~0ull || pg_dm[u].ver == 0xFFFFFFFFu) ? 2 : 1;
            if (pg_dm_state[u] == 2) { how = "reads-all-ones"; }
        }
        pg_head(&r, "fw-dmar-status");
        pg_ksrc(&r, "DMAR");
        pg_kd(&r, "unit", u); pg_kx(&r, "regbase", base); pg_ks(&r, "reach", how);
        if (pg_dm_state[u] == 1) { pg_kx(&r, "ver", pg_dm[u].ver); pg_kx(&r, "cap", pg_dm[u].cap); pg_kx(&r, "ecap", pg_dm[u].ecap); }
        pg_emit(&r, pg_dm_state[u] == 1);
        if (pg_dm_state[u] == 1) {
            pg_head(&r, "fw-dmar-gsts");
            pg_ksrc(&r, "DMAR");
            pg_kd(&r, "unit", u); pg_kx(&r, "gsts", pg_dm[u].gsts); pg_kx(&r, "rtaddr", pg_dm[u].rtaddr); pg_kx(&r, "irta", pg_dm[u].irta);
            pg_emit(&r, 1);
        }
    }
}

/* ONE `pci-xhci-legsup` row per xHCI the scan described (at most four): BAR0 from the configuration space (the same dwords the `pci-xhci-bar` row prints), its capability
 * registers and extended-capability headers by loads. `extcaps` is the list as `id@offset ` pairs (id two hex digits, offset in bytes from BAR0, minimal hex), every header the walk
 * saw; a list longer than the row can carry within the emitter's 256 bytes is cut at the last pair that fits and ends `...` (the walk itself, and `usblegsup`, are not cut). */
static void pg_legsup(unsigned i) {
    struct pgb r; struct pg_mmio m; const char *how = "unread"; uintptr_t va = 0; int soft = 0, got;
    unsigned b = pg_usb[i].b, d = pg_usb[i].d, f = pg_usb[i].f;
    uint32_t bar0 = pg_cfg(b, d, f, 0x10), bar1 = pg_cfg(b, d, f, 0x14);
    uint64_t base = 0; uint32_t len = PG_XH_BYTES; unsigned bt = (bar0 >> 1) & 3u;
    pg_lg_state[i] = 0; got = 0;
    if (bar0 & 1u) { how = "bar0-is-io"; }
    else if (bt == 1u || bt == 3u) { how = "bar0-type-not-read"; }
    else {
        base = (bt == 2u) ? ((((uint64_t)bar1 << 32) | bar0) & ~0xFull) : (bar0 & ~0xFull);
#ifdef SCENARIO_P3G0G_BOX_HELD_FIRST_PAGE
        if (base >= DIRECT_MAP_MAX) { (void)vmm_map_device(base, 0x1000ull, DEV_UC); }   /* the lab's stand-in for the body's own box, which maps the controller's first page before the scan runs */
#endif
        got = pg_mmio_reach(base, len, &how, &va, &soft);
        if (!got && soft) {                             /* a smaller window: an exact repeat of the box's own first-page map is silent */
            len = PG_XH_BYTES_S;
            got = pg_mmio_reach(base, len, &how, &va, &soft);
            if (got) { how = (got == 1) ? "direct-0x1000" : "device-0x1000"; }
        }
    }
    if (got) {
        struct pg_extctx x; uint64_t bars[PG_MAXUSB + PG_MAXNVME]; uint32_t wlen = len; int xhow;
        m.va = va; m.len = len;
#ifdef SCENARIO_P3G0H_WINDOW_ONE_0X20
        wlen = PG_XH_SCEN_LEN;                          /* the lab's stand-in: window one, as the walk is told, is 0x20 bytes */
#endif
        x.base = base; x.va1 = va; x.mapped1 = len; x.m2.va = 0; x.m2.len = 0; x.how2 = "unread";
        xhow = pg_xlegsup(pg_mmio_rd, &m, wlen, pg_cap_of(base, bars, pg_bar_rows(bars)), pg_ext_map, &x, &pg_lg[i]);
        pg_lg_state[i] = pg_lg[i].allones ? 2 : 1;
        if (pg_lg[i].allones) { how = "reads-all-ones"; }
        else if (xhow == 2) { how = "ext-past-the-next-bar-not-mapped"; }   /* C9-P3g0h: the cap, the cause lives in the reach; the state is `truncated` */
        else if (xhow == 3) { how = x.how2; }
    }
    pg_head(&r, "pci-xhci-legsup");
    pg_ksrc(&r, "xhci");
    pg_key(&r, "bdf"); pg_c(&r, '"'); pg_bdfs(&r, b, d, f); pg_c(&r, '"');
    pg_ks(&r, "reach", how);
    if (pg_lg_state[i] == 1) {
        const struct pg_xw *w = &pg_lg[i];
        pg_kxw(&r, "hccparams1", w->hcc1, 8);
        pg_key(&r, "extcaps"); pg_c(&r, '"');
        if (w->n == 0) { pg_s(&r, "none"); }
        unsigned fit = pg_cut_pairs(r.pos, w->off, w->n, w->truncated, w->have);
        for (unsigned k = 0; k < fit; k++) {
            unsigned od = pg_pair_len(w->off[k]) - 4u;
            pg_c(&r, DD_HEX[(w->id[k] >> 4) & 0xF]); pg_c(&r, DD_HEX[w->id[k] & 0xF]); pg_c(&r, '@');
            for (int s = (int)od - 1; s >= 0; s--) { pg_c(&r, DD_HEX[(w->off[k] >> (s * 4)) & 0xF]); }
            pg_c(&r, ' ');
        }
        if (fit < w->n) { pg_s(&r, "..."); }                   /* cut at the last whole pair */
        pg_c(&r, '"');
        pg_ks(&r, "walk", w->truncated ? "truncated" : "complete");
        if (w->have) { pg_kxw(&r, "usblegsup", w->legsup, 8); }
    }
    pg_emit(&r, pg_lg_state[i] == 1);
}

static void pg_mmio_scan(void) {
    for (unsigned i = 0; i < 4u; i++) { pg_dm_state[i] = 0; pg_lg_state[i] = 0; }
    pg_dmar_status();
    for (unsigned i = 0; i < pg_nusb && i < PG_MAXUSB && i < 4u; i++) { pg_legsup(i); }
}

/* ── the root pointer: the loader's ACPI ranges, then the legacy areas ── */
static int pg_scan_rsdp(uint64_t a, uint64_t b, uint64_t *hit) {
    a = (a + 15u) & ~15ull;
    if (a >= DIRECT_MAP_MAX) { return 0; }
    if (b > DIRECT_MAP_MAX) { b = DIRECT_MAP_MAX; }
    for (uint64_t p = a; p + 20u <= b; p += 16u) {
        const uint8_t *q = (const uint8_t *)phys_to_virt(p);
        if (q[0] == 'R' && q[1] == 'S' && q[2] == 'D' && q[3] == ' ' && q[4] == 'P' && q[5] == 'T' && q[6] == 'R' && q[7] == ' '
            && pg_sum_ok(q, 20u)) { *hit = p; return 1; }
    }
    return 0;
}

static void pg_owed(const char *item, const char *reason) {
    struct pgb r;
    pg_head(&r, "owed");
    pg_ks(&r, "item", item); pg_ks(&r, "reason", reason);
    pg_emit(&r, 1);
}

static void p3g0c_scan(void) {
    struct pgb r;
    pg_rows = 0; pg_ok = 0; pg_over = 0; pg_unreached = 0;
    pg_rsdp_found = 0; pg_dmar_present = 0; pg_madt_present = 0; pg_ntab = 0; pg_nsc = 0; pg_nrng_unread = 0;
    pg_ndrhd = pg_nrmrr = pg_nscope = pg_nioapic = pg_niso = pg_nlapic = pg_nfn = pg_nbus = pg_nbridge = pg_nusb = pg_nnvme = pg_nstor = 0;
    for (unsigned i = 0; i < 4u; i++) { pg_regbase[i] = 0; pg_ioapic_addr[i] = 0; pg_ioapic_gsi[i] = 0; pg_hitab[i] = 0; }
    for (unsigned i = 0; i < PG_MAXUSB; i++) { pg_usb_drhd[i] = 0; pg_usb_all[i] = 0; }
    pg_nhitab = 0; pg_where = "none"; pg_root_ok = 0;
    for (unsigned i = 0; i < 256u; i++) { pg_seen[i] = 0; }
    pg_scanned = 1;

    /* the loader's memory map: how much there is and where the ACPI ranges lie, even those that cannot be read */
    pg_head(&r, "fw-map");
    pg_ksrc(&r, "loader-memory-map");
    pg_kd(&r, "valid", pg_map_valid); pg_kd(&r, "entries", pg_nmap); pg_kd(&r, "acpi_ranges", pg_nrng); pg_kx(&r, "usable_top", pg_top);
    pg_emit(&r, pg_map_valid);
    for (unsigned i = 0; i < pg_nrng; i++) {
        int all = pg_rng[i].base + pg_rng[i].len <= DIRECT_MAP_MAX, some = pg_rng[i].base < DIRECT_MAP_MAX;
        pg_head(&r, "fw-map-range");
        pg_ksrc(&r, "loader-memory-map");
        pg_kd(&r, "type", pg_rng[i].type); pg_kx(&r, "base", pg_rng[i].base); pg_kx(&r, "len", pg_rng[i].len);
        pg_ks(&r, "reached", all ? "yes" : (some ? "partial" : "no"));
        if (!all) { pg_nrng_unread++; }
        pg_emit(&r, all);
    }

    /* the root pointer: first the bytes below the EBDA, then the legacy BIOS area, then each ACPI range the map names */
    uint64_t root = 0; int found = 0; const char *where = "none";
    uint32_t ebda = pg_le16((const uint8_t *)phys_to_virt(0x40E)) << 4;
    if (ebda >= 0x80000u && ebda < 0xA0000u) { found = pg_scan_rsdp(ebda, ebda + 1024u, &root); if (found) { where = "ebda"; } }
    if (!found) { found = pg_scan_rsdp(0xE0000u, 0x100000u, &root); if (found) { where = "legacy-bios-area"; } }
    for (unsigned i = 0; i < pg_nrng && !found; i++) {
        found = pg_scan_rsdp(pg_rng[i].base, pg_rng[i].base + pg_rng[i].len, &root);
        if (found) { where = pg_rng[i].type == 3u ? "map-type-3" : "map-type-4"; }
    }
    if (!found) {
        pg_head(&r, "fw-root");
        pg_ksrc(&r, "RSDP"); pg_ks(&r, "reached", "no");
        pg_ks(&r, "reason", pg_nrng_unread ? "above-map-or-absent" : "absent");
        pg_ks(&r, "searched", "ebda,bios,map3,map4");
        pg_kd(&r, "acpi_ranges", pg_nrng); pg_kd(&r, "ranges_unread", pg_nrng_unread);
        pg_emit(&r, 0);
    } else {
        pg_rsdp_found = 1; pg_rsdp_at = root; pg_where = where;
        const uint8_t *rp = (const uint8_t *)phys_to_virt(root);
        pg_rsdp_rev = rp[15];
        uint64_t xs = (rp[15] >= 2u) ? pg_le64(rp + 24) : 0, rs = pg_le32(rp + 16);
        uint64_t rootaddr = xs ? xs : rs; int is64 = xs ? 1 : 0;
        pg_root_at = rootaddr; pg_root_is64 = (unsigned)is64;
        const uint8_t *h = pg_map(rootaddr, 36u);
        uint32_t hlen = h ? pg_le32(h + 4) : 0;
        const uint8_t *hh = (h && hlen >= 36u) ? pg_map(rootaddr, hlen) : 0;
        pg_head(&r, "fw-root");
        pg_ksrc(&r, "RSDP"); pg_ks(&r, "reached", "yes"); pg_kx(&r, "at", root); pg_ks(&r, "where", where);
        pg_kd(&r, "rev", rp[15]);
        pg_emit(&r, 1);
        pg_head(&r, "fw-root-table");
        pg_ksrc(&r, "RSDP"); pg_ks(&r, "root", is64 ? "XSDT" : "RSDT"); pg_kx(&r, "root_at", rootaddr);
        pg_ks(&r, "root_reached", hh ? "yes" : "no");
        if (hh) { pg_kd(&r, "root_len", hlen); pg_kd(&r, "root_cksum", (uint32_t)pg_sum_ok(hh, hlen)); }
        pg_emit(&r, hh != 0);
        pg_root_ok = hh != 0;
        if (hh) {
            uint32_t n = (hlen - 36u) / (is64 ? 8u : 4u);
            const uint8_t *dmar = 0, *madt = 0; uint32_t dmar_len = 0, madt_len = 0; uint64_t dmar_at = 0, madt_at = 0;
            if (n > PG_MAXTAB) { n = PG_MAXTAB; }
            for (uint32_t i = 0; i < n; i++) {
                uint64_t ta = is64 ? pg_le64(hh + 36u + i * 8u) : pg_le32(hh + 36u + i * 4u);
                const uint8_t *t = pg_map(ta, 36u);
                uint32_t tl = t ? pg_le32(t + 4) : 0;
                const uint8_t *tt = (t && tl >= 36u) ? pg_map(ta, tl) : 0;
                pg_head(&r, "fw-table");
                pg_ksrc(&r, is64 ? "XSDT" : "RSDT"); pg_kd(&r, "index", i); pg_kx(&r, "at", ta);
                if (t) { pg_ksig(&r, "sig", t); } else { pg_ks(&r, "sig", "none"); }
                pg_ks(&r, "reached", tt ? "yes" : "no");
                if (tt) {
                    pg_kd(&r, "len", tl); pg_kd(&r, "cksum", (uint32_t)pg_sum_ok(tt, tl));
                    for (int k = 0; k < 4; k++) { pg_sigs[pg_ntab][k] = (char)t[k]; }
                    if (t[0] == 'D' && t[1] == 'M' && t[2] == 'A' && t[3] == 'R') { dmar = tt; dmar_len = tl; dmar_at = ta; }
                    if (t[0] == 'A' && t[1] == 'P' && t[2] == 'I' && t[3] == 'C') { madt = tt; madt_len = tl; madt_at = ta; }
                } else {
                    if (pg_nhitab < 4u) { pg_hitab[pg_nhitab] = ta; }
                    pg_nhitab++;
                    for (int k = 0; k < 4; k++) { pg_sigs[pg_ntab][k] = t ? (char)t[k] : '?'; }
                }
                pg_ntab++;
                pg_emit(&r, tt != 0);
                if (tt && t[0] == 'F' && t[1] == 'A' && t[2] == 'C' && t[3] == 'P' && tl >= 44u) {
                    uint64_t da = (tl >= 148u) ? pg_le64(tt + 140) : 0;
                    if (!da) { da = pg_le32(tt + 40); }
                    const uint8_t *dt = pg_map(da, 36u);
                    pg_head(&r, "fw-dsdt");
                    pg_ksrc(&r, "FACP"); pg_kx(&r, "at", da);
                    if (dt) { pg_ksig(&r, "sig", dt); pg_kd(&r, "len", pg_le32(dt + 4)); } else { pg_ks(&r, "sig", "none"); }
                    pg_ks(&r, "reached", dt ? "yes" : "no");
                    pg_ks(&r, "aml", "not-parsed");
                    pg_emit(&r, dt != 0);
                }
            }
#ifdef PLANT_P3G0C_DMAR_PHANTOM
            /* THE PLANT (L19): the translation unit's table claimed PRESENT with no table behind it, so a cell with no device
             * records a unit it does not have and the cell comparison reds */
            if (!dmar) { pg_dmar_present = 1; }
#endif
            if (dmar) { pg_dmar_present = 1; pg_dmar_parse(dmar, dmar_len, dmar_at); }
            if (madt) { pg_madt_present = 1; pg_madt_parse(madt, madt_len, madt_at); }
        }
    }

    /* the PCI tree, by the configuration mechanism, across the bridges */
    pg_walk(0, 0);
    {
        unsigned extra = 0;
        for (unsigned b = 1; b < 256u; b++) {
            if (pg_seen[b]) { continue; }
            for (unsigned d = 0; d < 32u; d++) { if ((pg_cfg(b, d, 0, 0) & 0xFFFFu) != 0xFFFFu) { extra++; } }
        }
        pg_head(&r, "pci-walk");
        pg_ksrc(&r, "pci-config");
        pg_kd(&r, "functions", pg_nfn); pg_kd(&r, "rows_written", pg_nfn < PG_MAXFN ? pg_nfn : PG_MAXFN);
        pg_kd(&r, "buses", pg_nbus); pg_kd(&r, "bridges", pg_nbridge); pg_kd(&r, "xhci", pg_nusb);
        pg_kd(&r, "function0_on_unreached_buses", extra);
        pg_emit(&r, pg_nfn <= PG_MAXFN);
    }
    for (unsigned i = 0; i < pg_nusb && i < PG_MAXUSB; i++) { pg_xhci(i, pg_usb[i].b, pg_usb[i].d, pg_usb[i].f); }
    for (unsigned i = 0; i < pg_nnvme && i < PG_MAXNVME; i++) { pg_nvme(pg_nv[i].b, pg_nv[i].d, pg_nv[i].f); }
    for (unsigned i = 0; i < pg_nstor && i < PG_MAXSTOR; i++) { pg_stor(pg_sf[i].b, pg_sf[i].d, pg_sf[i].f); }
    for (unsigned k = 0; k < 3u; k++) {   /* C9-P3g0f: each described function's message-signalled-interrupt capability registers, after all the function rows */
        unsigned mb, md, mf;
        for (unsigned i = 0; pg_msi_fn(k, i, &mb, &md, &mf); i++) { pg_msi(mb, md, mf); }
    }

    pg_mmio_scan();   /* C9-P3g0g: each translation unit's status registers and each xHCI's legacy-support ownership, by loads, after the msi rows and before the owed rows */

    /* what the body cannot read from here, written as rows that say so (C9-P3g0g: the translation-enabled and firmware-ownership items are read now, their two owed rows are gone) */
    pg_owed("interrupt-routing-method", "the _PRT method is AML in the DSDT: not parsed");
    pg_owed("msix-table-and-pending-bits", "the control words are read (pci-msi); the MSI-X table's contents and its pending bits live in the controller's BAR: not read");
}

/* ── the summary block: THE OWNER'S CHANNEL (his stick has no serial; he photographs the end of the boot).
 * AT MOST 24 lines of AT MOST 150 columns, structurally: every line is built in a bounded buffer and cut at 150 columns,
 * and a line past the 24th is dropped (the last is always `end`, reserved). ── */
#define PG_SUMLINES 24
#define PG_SUMCOLS  150
static char pg_ln[PG_SUMCOLS + 2];
static unsigned pg_lnn, pg_sumn, pg_sumdrop;
static void sl_c(char c) { if (pg_lnn < PG_SUMCOLS) { pg_ln[pg_lnn++] = c; } }
static void sl_s(const char *s) { while (*s) { sl_c(*s++); } }
static void sl_h(uint64_t v) {
    int n = 1; while (n < 16 && (v >> (n * 4))) { n++; }
    sl_s("0x");
    for (int i = n - 1; i >= 0; i--) { sl_c(DD_HEX[(v >> (i * 4)) & 0xF]); }
}
static void sl_x(uint64_t v) {   /* bare hex, no prefix */
    int n = 1; while (n < 16 && (v >> (n * 4))) { n++; }
    for (int i = n - 1; i >= 0; i--) { sl_c(DD_HEX[(v >> (i * 4)) & 0xF]); }
}
static void sl_xw(uint64_t v, int digits) {   /* bare hex, fixed width */
    for (int i = digits - 1; i >= 0; i--) { sl_c(DD_HEX[(v >> (i * 4)) & 0xF]); }
}
static void sl_d(uint32_t v) {
    char t[10]; int n = 0;
    if (v == 0) { sl_c('0'); return; }
    while (v) { t[n++] = (char)('0' + v % 10u); v /= 10u; }
    while (n) { sl_c(t[--n]); }
}
static void sl_open(void) { pg_lnn = 0; sl_s("P3G0C-SUMMARY: "); }
static void sl_close(int last) {
    if (pg_sumn >= PG_SUMLINES - 1u && !last) { pg_sumdrop++; return; }   /* the 24th line is `end` */
    for (unsigned i = 0; i < pg_lnn; i++) { serial_putc(pg_ln[i]); }
    serial_putc('\n');
    pg_sumn++;
}

/* the capability ids of one function with their offsets (`11@90 `), or `none` when the status word lists none: ONE walker for the NVMe line and the
 * storage line of the summary (C9-P3g0e; the NVMe line's text is the same bytes it had when it carried its own copy). The xHCI line keeps its own
 * (`none ` with a trailing space before `dmar=`). Configuration-space reads only. */
static void sl_capids(unsigned b, unsigned d, unsigned f) {
    if (pg_cfg16(b, d, f, 0x06) & 0x10u) {
        unsigned ptr = pg_cfg8(b, d, f, 0x34) & 0xFCu, guard = 0;
        while (ptr >= 0x40u && guard++ < 8u) { sl_x(pg_cfg8(b, d, f, ptr)); sl_c('@'); sl_x(ptr); sl_c(' '); ptr = pg_cfg8(b, d, f, ptr + 1u) & 0xFCu; }
    } else { sl_s("none"); }
}

/* the last thing the boot prints (kmain calls this once, right before BODY-HALT) */
void p3g0c_finish(void) {
    if (!pg_scanned) {
#if P3G0C_PEN_SCAN
        pg_record = 0;
        p3g0c_scan();
#else
        return;
#endif
    }
    pg_sumn = 0; pg_sumdrop = 0;
    sl_open(); sl_s("begin mode="); sl_s(pg_record ? "record" : "print"); sl_s(" rows="); sl_d(pg_rows); sl_s(" ok="); sl_d(pg_ok);
    sl_s(" too-long="); sl_d(pg_over); sl_s(" reached=no:"); sl_d(pg_unreached); sl_close(0);
    sl_open(); sl_s("rsdp=");
    if (pg_rsdp_found) {
        sl_s("FOUND at "); sl_h(pg_rsdp_at); sl_s(" rev="); sl_d(pg_rsdp_rev); sl_s(" via="); sl_s(pg_where);
        sl_s(pg_root_is64 ? " root=XSDT at " : " root=RSDT at "); sl_h(pg_root_at);
        if (!pg_root_ok) { sl_s(" reached=no"); }
    } else {
        sl_s("NOT-FOUND map="); sl_s(pg_map_valid ? "valid" : "none"); sl_s(" acpi-ranges="); sl_d(pg_nrng); sl_s(" above-direct-map="); sl_d(pg_nrng_unread);
    }
    sl_close(0);
    sl_open(); sl_s("tables="); sl_d(pg_ntab); sl_s(":");
    for (unsigned i = 0; i < pg_ntab && i < 20u; i++) { sl_c(' '); for (int k = 0; k < 4; k++) { sl_c(pg_sigs[i][k]); } }
    if (pg_ntab > 20u) { sl_s(" ..."); }
    sl_close(0);
    {   /* every ACPI range of the loader's map above the direct map: reached=no with its ADDRESS (at most 3 lines, then a count) */
        unsigned shown = 0;
        for (unsigned i = 0; i < pg_nrng; i++) {
            if (pg_rng[i].base + pg_rng[i].len <= DIRECT_MAP_MAX) { continue; }
            if (shown < 3u) {
                sl_open(); sl_s("reached=no range type="); sl_d(pg_rng[i].type); sl_s(" at "); sl_h(pg_rng[i].base);
                sl_s(" len="); sl_h(pg_rng[i].len); sl_close(0);
            }
            shown++;
        }
        if (shown > 3u) { sl_open(); sl_s("reached=no ranges: "); sl_d(shown - 3u); sl_s(" more not listed"); sl_close(0); }
        for (unsigned i = 0; i < pg_nhitab && i < 3u; i++) {
            sl_open(); sl_s("reached=no table at "); sl_h(pg_hitab[i]); sl_close(0);
        }
        if (pg_nhitab > 3u) { sl_open(); sl_s("reached=no tables: "); sl_d(pg_nhitab - 3u); sl_s(" more not listed"); sl_close(0); }
    }
    int tabs_read = pg_rsdp_found && pg_root_ok;   /* a table list that was not read says nothing about a table's absence */
    sl_open(); sl_s("dmar="); sl_s(pg_dmar_present ? "PRESENT" : (tabs_read ? "ABSENT" : "UNKNOWN (the table list was not read)"));
    if (pg_dmar_present) {
        sl_s(" units="); sl_d(pg_ndrhd); sl_s(" regbase");
        for (unsigned i = 0; i < pg_ndrhd && i < 4u; i++) { sl_c(' '); sl_h(pg_regbase[i]); }
        sl_s(" scopes="); sl_d(pg_nscope); sl_s(" rmrr="); sl_d(pg_nrmrr);
    }
    sl_close(0);
    sl_open(); sl_s("madt="); sl_s(pg_madt_present ? "PRESENT" : (tabs_read ? "ABSENT" : "UNKNOWN (the table list was not read)"));
    if (pg_madt_present) {
        sl_s(" lapics="); sl_d(pg_nlapic); sl_s(" ioapics="); sl_d(pg_nioapic);
        for (unsigned i = 0; i < pg_nioapic && i < 4u; i++) { sl_c(' '); sl_h(pg_ioapic_addr[i]); sl_s("/gsi"); sl_d(pg_ioapic_gsi[i]); }
    }
    sl_close(0);
    if (pg_madt_present) {
        sl_open(); sl_s("overrides="); sl_d(pg_niso); sl_s(" (irq>gsi)");
        for (unsigned i = 0; i < pg_niso && i < 10u; i++) { sl_c(' '); sl_d(pg_iso_src[i]); sl_c('>'); sl_d(pg_iso_gsi[i]); }
        sl_close(0);
    }
    sl_open(); sl_s("pci functions="); sl_d(pg_nfn); sl_s(" buses="); sl_d(pg_nbus); sl_s(" bridges="); sl_d(pg_nbridge); sl_s(" xhci="); sl_d(pg_nusb); sl_s(" nvme="); sl_d(pg_nnvme); sl_s(" stor="); sl_d(pg_nstor); sl_close(0);
    for (unsigned i = 0; i < pg_nusb && i < PG_MAXUSB && i < 2u; i++) {
        unsigned b = pg_usb[i].b, d = pg_usb[i].d, f = pg_usb[i].f;
        uint32_t bar0 = pg_cfg(b, d, f, 0x10), bar1 = pg_cfg(b, d, f, 0x14);
        sl_open(); sl_s("xhci "); sl_xw(b, 2); sl_c(':'); sl_xw(d, 2); sl_c('.'); sl_xw(f, 1);
        sl_s(" id="); sl_xw(pg_cfg16(b, d, f, 0x00), 4); sl_c(':'); sl_xw(pg_cfg16(b, d, f, 0x02), 4);
        sl_s(" cmd="); sl_h(pg_cfg16(b, d, f, 0x04)); sl_s(" line="); sl_h(pg_cfg8(b, d, f, 0x3C)); sl_s(" pin="); sl_d(pg_cfg8(b, d, f, 0x3D));
        sl_s(" bar0="); sl_h((((bar0 >> 1) & 3u) == 2u) ? ((((uint64_t)bar1 << 32) | bar0) & ~0xFull) : (bar0 & ~0xFull));
        sl_s(" caps=");
        if (pg_cfg16(b, d, f, 0x06) & 0x10u) {
            unsigned ptr = pg_cfg8(b, d, f, 0x34) & 0xFCu, guard = 0;
            while (ptr >= 0x40u && guard++ < 8u) { sl_x(pg_cfg8(b, d, f, ptr)); sl_c('@'); sl_x(ptr); sl_c(' '); ptr = pg_cfg8(b, d, f, ptr + 1u) & 0xFCu; }
        } else { sl_s("none "); }
        sl_s("dmar=");
        if (pg_usb_drhd[i]) { for (unsigned u = 0; u < 8u; u++) { if (pg_usb_drhd[i] & (1u << u)) { sl_s("drhd"); sl_d(u); sl_c(','); } } }
        else if (pg_usb_all[i]) { sl_s("all"); }
        else { sl_s(tabs_read ? "none" : "unknown"); }
        sl_close(0);
    }
    if (pg_nusb > 2u) { sl_open(); sl_s("xhci: "); sl_d(pg_nusb - 2u); sl_s(" more not listed"); sl_close(0); }
    for (unsigned i = 0; i < pg_nnvme && i < PG_MAXNVME && i < 2u; i++) {   /* C9-P3g0d: the disk's own interrupt pin and capability ids, on the screen */
        unsigned b = pg_nv[i].b, d = pg_nv[i].d, f = pg_nv[i].f;
        sl_open(); sl_s("nvme "); sl_xw(b, 2); sl_c(':'); sl_xw(d, 2); sl_c('.'); sl_xw(f, 1);
        sl_s(" id="); sl_xw(pg_cfg16(b, d, f, 0x00), 4); sl_c(':'); sl_xw(pg_cfg16(b, d, f, 0x02), 4);
        sl_s(" command="); sl_h(pg_cfg16(b, d, f, 0x04)); sl_s(" line="); sl_h(pg_cfg8(b, d, f, 0x3C)); sl_s(" pin="); sl_d(pg_cfg8(b, d, f, PG_NVME_PIN_OFF));
        sl_s(" caps="); sl_capids(b, d, f);
        sl_close(0);
    }
    if (pg_nnvme > 2u) { sl_open(); sl_s("nvme: "); sl_d(pg_nnvme - 2u); sl_s(" more not listed"); sl_close(0); }
    for (unsigned i = 0; i < pg_nstor && i < PG_MAXSTOR && i < 2u; i++) {   /* C9-P3g0e: the other storage controllers' own interrupt pin and capability ids, on the screen */
        unsigned b = pg_sf[i].b, d = pg_sf[i].d, f = pg_sf[i].f;
        sl_open(); sl_s("stor "); sl_xw(b, 2); sl_c(':'); sl_xw(d, 2); sl_c('.'); sl_xw(f, 1);
        sl_s(" class="); sl_xw(pg_cfg(b, d, f, 8) >> 8, 6);
        sl_s(" command="); sl_h(pg_cfg16(b, d, f, 0x04)); sl_s(" line="); sl_h(pg_cfg8(b, d, f, 0x3C)); sl_s(" pin="); sl_d(pg_cfg8(b, d, f, PG_STOR_PIN_OFF));
        sl_s(" caps="); sl_capids(b, d, f);
        sl_close(0);
    }
    if (pg_nstor > 2u) { sl_open(); sl_s("stor: "); sl_d(pg_nstor - 2u); sl_s(" more not listed"); sl_close(0); }
    {   /* C9-P3g0f: the message-signalled-interrupt capability registers of the described functions, on the screen: one line per function that lists MSI or
         * MSI-X, in the order the controller lines print (xHCI, NVMe, storage), at most PG_MSI_SHOWN, then a count. The control word is printed raw (4 hex
         * digits); the table and pending-bit locators are `<BIR>+<offset>` (the low three bits of the dword are the BAR index, the rest the offset). */
        unsigned shown = 0, total = 0, mb, md, mf;
        for (unsigned k = 0; k < 3u; k++) {
            for (unsigned i = 0; pg_msi_fn(k, i, &mb, &md, &mf); i++) {
                unsigned pm = pg_capfind(mb, md, mf, PG_ID_MSI), px = pg_capfind(mb, md, mf, PG_ID_MSIX);
                if (!pm && !px) { continue; }
                total++;
                if (shown >= PG_MSI_SHOWN) { continue; }
                shown++;
                sl_open(); sl_s("msi "); sl_xw(mb, 2); sl_c(':'); sl_xw(md, 2); sl_c('.'); sl_xw(mf, 1);
                if (pm) { sl_s(" msi=0x"); sl_xw(pg_cfg16(mb, md, mf, pm + PG_MSI_CTL_OFF), 4); }
                if (px) {
                    sl_s(" msix=0x"); sl_xw(pg_cfg16(mb, md, mf, px + PG_MSI_CTL_OFF), 4);
                    if (pg_msix_locators_inside(px)) {
                        uint32_t t = pg_cfg(mb, md, mf, px + 4u), p = pg_cfg(mb, md, mf, px + 8u);
                        sl_s(" tbl="); sl_d(t & 7u); sl_c('+'); sl_h(t & ~7u); sl_s(" pba="); sl_d(p & 7u); sl_c('+'); sl_h(p & ~7u);
                    }
                }
                sl_close(0);
            }
        }
        if (total > PG_MSI_SHOWN) { sl_open(); sl_s("msi: "); sl_d(total - PG_MSI_SHOWN); sl_s(" more not listed"); sl_close(0); }
    }
    {   /* C9-P3g0g, in the place of the owed translation-enabled line: the translation units' own registers as the scan loaded them (bare hex: VER is not listed; GSTS for up to four
         * units, CAP and ECAP for the first two; `-` is a unit whose registers were not read or read all-ones). `dmar: none` when the table named no unit. */
        sl_open();
        if (pg_ndrhd == 0) { sl_s("dmar: none"); }
        else {
            sl_s("dmar units="); sl_d(pg_ndrhd); sl_s(" gsts=");
            for (unsigned u = 0; u < pg_ndrhd && u < 4u; u++) { if (u) { sl_c(','); } if (pg_dm_state[u] == 1) { sl_x(pg_dm[u].gsts); } else { sl_c('-'); } }
            sl_s(" cap=");
            for (unsigned u = 0; u < pg_ndrhd && u < 2u; u++) { if (u) { sl_c(','); } if (pg_dm_state[u] == 1) { sl_x(pg_dm[u].cap); } else { sl_c('-'); } }
            sl_s(" ecap=");
            for (unsigned u = 0; u < pg_ndrhd && u < 2u; u++) { if (u) { sl_c(','); } if (pg_dm_state[u] == 1) { sl_x(pg_dm[u].ecap); } else { sl_c('-'); } }
        }
        sl_close(0);
    }
    sl_open(); sl_s("owed interrupt-routing-method: not read (_PRT is AML in the DSDT)"); sl_close(0);
    sl_open(); sl_s("owed msix-table-and-pending-bits: not read (they live in the controller's BAR)"); sl_close(0);
    {   /* C9-P3g0g, in the place of the owed firmware-ownership line: USBLEGSUP of the first two xHCIs (the header dword of capability id 1, 8 hex digits), `absent` when the whole list was
         * walked and holds none, `truncated` when the walk stopped before its end with none found, `unread` / `all-ones` when the controller's registers were not read / read all-ones */
        sl_open();
        if (pg_nusb == 0) { sl_s("legsup: none"); }
        else {
            sl_s("legsup");
            for (unsigned i = 0; i < pg_nusb && i < PG_MAXUSB && i < 2u; i++) {
                sl_c(' '); sl_xw(pg_usb[i].b, 2); sl_c(':'); sl_xw(pg_usb[i].d, 2); sl_c('.'); sl_xw(pg_usb[i].f, 1); sl_c('=');
                if (pg_lg_state[i] == 1) {
                    if (pg_lg[i].have) { sl_s("0x"); sl_xw(pg_lg[i].legsup, 8); } else { sl_s(pg_lg[i].truncated ? "truncated" : "absent"); }
                } else { sl_s(pg_lg_state[i] == 2 ? "all-ones" : "unread"); }
            }
        }
        sl_close(0);
        if (pg_nusb > 2u) { sl_open(); sl_s("legsup: "); sl_d(pg_nusb - 2u); sl_s(" more not listed"); sl_close(0); }   /* a second line only when more xHCIs exist (RE-MINT 1 point 6) */
    }
    sl_open(); sl_s("end lines="); sl_d(pg_sumn + 1u); sl_s(" dropped="); sl_d(pg_sumdrop); sl_close(1);
}
/* ── C9-P3g0c END ── */

int disk_record_device_discovery(int block_present, const struct ata_traits *bt, int net_class,
                                 const uint8_t net_mac[6], int net_mac_valid,
                                 int clock_present, uint64_t clock_epoch) {
    uint8_t buf[256];
    uint32_t pos;
    int ok = 1, count = 0;

    /* ── block: ata_present's verdict (present/absent) + (i) the IDENTIFY traits, when read ── */
    pos = dd_build_block_row(buf, block_present, bt);
    ok &= dd_emit_row(buf, pos); count++;

    /* ── network: the wire self-check's class + the exported MAC (never the file-static PCI id) ── */
    pos = dd_build_network_row(buf, net_class, net_mac, net_mac_valid);
    ok &= dd_emit_row(buf, pos); count++;

    /* ── clock: rtc_read's presence + clock_epoch_seconds' epoch ── */
    pos = dd_build_clock_row(buf, clock_present, clock_epoch);
    ok &= dd_emit_row(buf, pos); count++;

    serial_puts("DEVICE-DISCOVERY-COUNT: 0x");
    serial_puthex32((uint32_t)count);
    serial_puts("\n");
    pg_record = 1;
    p3g0c_scan();   /* C9-P3g0c: the firmware's tables and the PCI tree as observation rows, beside the three above */
    return ok && (count == 3);
}

/* ── C9-P1k — THE BOOT FACTS, BUILT WITH NO DISK WRITE: the SAME three builders above, called from the
 * pen branch (kmain.c) with no fs_record_append — never a second copy of the text (plan §2 item 1). */
uint32_t pen_build_boot_facts_text(uint8_t *out, uint32_t out_max, int block_present,
                                   const struct ata_traits *bt, int net_class, const uint8_t net_mac[6],
                                   int net_mac_valid, int clock_present, uint64_t clock_epoch) {
    uint8_t row[256];
    uint32_t cursor = 0, n;

    n = dd_build_block_row(row, block_present, bt);
    for (uint32_t k = 0; k < n && cursor < out_max; k++) { out[cursor++] = row[k]; }
    if (cursor < out_max) { out[cursor++] = '\n'; }

    n = dd_build_network_row(row, net_class, net_mac, net_mac_valid);
    for (uint32_t k = 0; k < n && cursor < out_max; k++) { out[cursor++] = row[k]; }
    if (cursor < out_max) { out[cursor++] = '\n'; }

    n = dd_build_clock_row(row, clock_present, clock_epoch);
    for (uint32_t k = 0; k < n && cursor < out_max; k++) { out[cursor++] = row[k]; }

    return cursor;
}

/* ── C7 P5 — THE SEALED-ARTIFACT ROWS (design/54 §3 B6; §5 L18/L19/L2/L14/L9; §7 P5; countersign archi
 * :4622, RE-MINT on :4620 READING 2 — the core self-attest runs in the REAL boot pipeline, not a test rig) ──
 * At bring-up the body names BOTH sealed released artifacts it runs on — its OWN core image (the body's own
 * released image, STAGED BY THE PIPELINE build.sh as a verbatim copy core.img and carried as a boot-time
 * multiboot module beside the sealed interpreter, read through the direct map exactly as the interpreter
 * image is — so the SAME production invocation every B6 boot uses carries and self-checks it, L9: our own
 * kernel, read whole) and the INTERPRETER (the sealed image) — by hash in ONE
 * record row EACH on its OWN record disk, each an fs_record_append riding the EXISTING record-pen act (no
 * 13th act kind; ROWS_ACT_COUNT stays 12). At EVERY LATER boot it RE-HASHES each artifact and compares TO
 * ITS ROW — the record is the reference, never a compiled-in constant (the core cannot carry its own
 * expected hash inside the bytes being hashed; archi :4615 rider 1). A REAL planted byte change in EITHER
 * artifact's module bytes (the PLANT_WORKER_IMAGE_TAMPER class — a real byte, never a flag; L19) makes the
 * re-hash disagree with the row and reds the boot attestation, each way independently; a clean boot passes.
 *
 * This is the body's OWN record-disk row (L18 — the body cannot sign into the estate's chain, so B6's
 * "record row … part of the body check" is a row the freestanding body reads at boot); the estate's
 * off-body attestation set is untouched. The on-metal hash reuses the EXISTING sha256 primitive (declared
 * extern here — the enclosure.c form; no new src/awigos/body header, so ATTESTED stays 88; archi :4615 rider 2).
 *
 * Runs ONLY when a CORE module is present — the RELEASED B6 configuration the pipeline stages (a 2-module
 * boot: -initrd sealed.img,core.img, both build.sh artifacts). Every existing 0/1-module boot (the other
 * production configs) leaves it inert — no row written, no re-check, existing boots byte-unchanged (A5). */
extern void sha256(const uint8_t *data, uint32_t len, uint8_t out[32]);

static const char SA_CORE_PREFIX[]   = "sealed-artifact artifact=core sha256=";
static const char SA_INTERP_PREFIX[] = "sealed-artifact artifact=interpreter sha256=";

static uint32_t sa_put_hex(uint8_t *buf, uint32_t pos, const uint8_t *d, uint32_t n) {
    for (uint32_t i = 0; i < n; i++) {
        buf[pos++] = (uint8_t)DD_HEX[(d[i] >> 4) & 0xF];
        buf[pos++] = (uint8_t)DD_HEX[d[i] & 0xF];
    }
    return pos;
}

/* Scan the fixed append-only record for the FIRST row that begins with `prefix`; on a hit, copy the 64 hex
 * chars that follow into out_hex[64] and return 1; else 0. A bounded walk over the record entries (each a
 * 16-byte RECK header + payload, sector-granular — disk.h): fs_record_read yields the payload length, and
 * the next entry sits span = ceil((16 + len)/512) sectors on. */
static int sa_find_row(const char *prefix, char out_hex[64]) {
    struct bfs_entry *e = fs_find("record");
    if (!e) { return 0; }
    uint32_t plen = str_len(prefix);
    uint32_t base = e->start_sector;
    uint32_t end  = base + e->length / SECTOR_SIZE;
    uint8_t buf[256]; uint32_t blen = 0;
    for (uint32_t sec = base, guard = 0; sec < end && guard < 4096u; guard++) {
        if (fs_record_read(sec, buf, sizeof(buf), &blen) != 0) { break; }
        if (blen >= plen + 64u && mem_eq(buf, prefix, plen)) {
            for (uint32_t i = 0; i < 64u; i++) { out_hex[i] = (char)buf[plen + i]; }
            return 1;
        }
        uint32_t span = (uint32_t)((sizeof(struct bfs_rechdr) + blen + SECTOR_SIZE - 1u) / SECTOR_SIZE);
        if (span == 0u) { break; }
        sec += span;
    }
    return 0;
}

/* BRING-UP: append ONE sealed-artifact row (prefix + 64 hex of the digest), read it back equal (it rode the
 * disk — L19), and print the row AS READ BACK. 1 iff appended + read-back byte-equal. */
static int sa_write_row(const char *prefix, const uint8_t digest[32]) {
    uint8_t buf[256];
    uint32_t pos = dd_put_str(buf, 0, prefix);
    pos = sa_put_hex(buf, pos, digest, 32);
    uint32_t start = 0;
    if (fs_record_append(buf, pos, &start) != 0) {
        serial_puts("SEALED-ARTIFACT: [append-FAIL]\n");
        return 0;
    }
    uint8_t back[256]; uint32_t blen = 0;
    int equal = (fs_record_read(start, back, sizeof(back), &blen) == 0)
                && blen == pos && mem_eq(back, buf, pos);
    serial_puts("SEALED-ARTIFACT WROTE: ");
    for (uint32_t i = 0; i < blen; i++) { serial_putc((char)back[i]); }
    serial_puts(equal ? " [readback=ok]\n" : " [readback=FAIL]\n");
    return equal;
}

/* EVERY LATER BOOT: read the stored row's 64 hex, hex-format the fresh digest, compare; print the verdict
 * with both hashes so the acceptance traces the re-check. 1 iff the fresh digest equals the row (PASS). */
static int sa_recheck_row(const char *name, const char *prefix, const uint8_t digest[32]) {
    char stored[64];
    if (!sa_find_row(prefix, stored)) {
        serial_puts("SEALED-ARTIFACT "); serial_puts(name);
        serial_puts(": FAIL (no row on the record)\n");
        return 0;
    }
    uint8_t fresh[64];
    (void)sa_put_hex(fresh, 0, digest, 32);            /* writes exactly 64 hex chars */
    int match = mem_eq(fresh, stored, 64);
    serial_puts("SEALED-ARTIFACT "); serial_puts(name);
    if (match) {
        serial_puts(": PASS (sha256=");
        for (int i = 0; i < 64; i++) { serial_putc(stored[i]); }
        serial_puts(" matches its row)\n");
    } else {
        serial_puts(": FAIL (row=");
        for (int i = 0; i < 64; i++) { serial_putc(stored[i]); }
        serial_puts(" got=");
        for (int i = 0; i < 64; i++) { serial_putc((char)fresh[i]); }
        serial_puts(")\n");
    }
    return match;
}

int disk_record_sealed_artifacts(uint64_t core_phys, uint64_t core_len,
                                 uint64_t interp_phys, uint64_t interp_len) {
    /* only in the released configuration where BOTH sealed artifacts are present as modules — otherwise
     * inert (an existing 0/1-module boot writes no row and re-checks nothing; existing boots unchanged). */
    if (core_phys == 0 || core_len == 0 || interp_phys == 0 || interp_len == 0) {
        return 1;
    }
    uint8_t core_dig[32], interp_dig[32];
    sha256((const uint8_t *)phys_to_virt(core_phys),   (uint32_t)core_len,   core_dig);
    sha256((const uint8_t *)phys_to_virt(interp_phys), (uint32_t)interp_len, interp_dig);

    char probe[64];
    int have = sa_find_row(SA_CORE_PREFIX, probe);   /* the two rows are written together; core presence == both */
    int ok;
    if (!have) {
        /* BRING-UP (A1): name each sealed artifact by hash in ONE record-pen row. */
        int c = sa_write_row(SA_CORE_PREFIX,   core_dig);
        int i = sa_write_row(SA_INTERP_PREFIX, interp_dig);
        serial_puts("SEALED-ARTIFACT-COUNT: 0x00000002\n");
        ok = c && i;
#ifdef PLANT_O01_REFUSE_FIRST_USE
        ok = 0;   /* O01 A2 PLANT: first use treated as a mismatch, so kmain refuses a fresh record's first boot */
#endif
    } else {
        /* EVERY LATER BOOT (A2): re-hash each artifact and compare TO ITS ROW; a tampered byte reds. */
        int c = sa_recheck_row("CORE",   SA_CORE_PREFIX,   core_dig);
        int i = sa_recheck_row("INTERP", SA_INTERP_PREFIX, interp_dig);
        ok = c && i;
#ifdef PLANT_O01_REFUSE_MATCH
        ok = 0;   /* O01 A3 PLANT: a re-boot whose re-hashes match their rows reported FAIL, so kmain refuses it */
#endif
    }
    return ok;
}

static int check_atomic_write_once(void) {
    uint32_t n = str_len(DISK_BLOB_SELF_A);
    int w1 = fs_blob_write_once("self-a", (const uint8_t *)DISK_BLOB_SELF_A, n);

    uint8_t back[128]; uint32_t blen = 0;
    struct bfs_entry *e = fs_find("self-a");
    int durable = e != 0 && fs_read_entry(e, back, sizeof(back), &blen) == 0
                  && blen == n && mem_eq(back, DISK_BLOB_SELF_A, n);

    /* a SECOND write to the same id must be refused and must NOT corrupt the first bytes. */
    const char *other = "SECOND WRITE — must be refused, must not corrupt the first blob's bytes.";
    int w2 = fs_blob_write_once("self-a", (const uint8_t *)other, str_len(other));

    uint8_t back2[128]; uint32_t blen2 = 0;
    struct bfs_entry *e2 = fs_find("self-a");
    int intact = e2 != 0 && fs_read_entry(e2, back2, sizeof(back2), &blen2) == 0
                 && blen2 == n && mem_eq(back2, DISK_BLOB_SELF_A, n);

    return w1 == 0 && durable && w2 != 0 && intact;
}

static int check_remove(void) {
    const char *z = "Awig OS body removable blob self-b — the handover removal tail.";
    int w = fs_blob_write_once("self-b", (const uint8_t *)z, str_len(z));
    int present_before = (fs_find("self-b") != 0);
    int rm = fs_remove("self-b");
    int gone = (fs_find("self-b") == 0);
    /* remove applies to blobs, NEVER the record: a remove of the record is refused. */
    int record_refused = (fs_remove("record") != 0);
    return w == 0 && present_before && rm == 0 && gone && record_refused;
}

/* C7-MAINT-BODY-READ-CHECK — the body's present-files walk is checked against the CURRENT disk layout
 * AS DATA (L14: a pin guards a PROPERTY not a location). The record disk carries, beyond the always-present
 * `record` + `founding-pack` and the self-check's own runtime `self-a` (self-b removed): the OPTIONAL CONTENT
 * src/awigos/body/mkdisk.py stages — the Awig OS gate blobs + the guest test key (C7 P3b-4g, mkdisk GATE_MODULES +
 * "syskey"), the named module to run (C7 P3b-5b-i, "runmod"), and the whole-tree archive (C7 P3b-5a-iii,
 * "govtree"). A clean boot with ANY subset of that content staged reads the disk honestly; an entry OUTSIDE
 * this known set still trips `unexpected` and reds the check (the guard stays able to fail). THESE NAMES ARE
 * DERIVED FROM mkdisk.py, not hand-counted — tests/test_c7_maint_body_read_check.py binds this list to
 * mkdisk.py's staged names as data, so a staging change reds until this list re-points. */
#define BODY_READ_WALK_MAX 16   /* >= record + founding-pack + 8 gate + syskey + runmod + govtree + self-a */

static int body_read_is_staged_content(const char *nm) {
    /* the optional content mkdisk.py can stage on the record disk — accepted (present, not unexpected). */
    return fs_name_eq(nm, "ker_init.py")   || fs_name_eq(nm, "keys.py")
        || fs_name_eq(nm, "crypto.py")     || fs_name_eq(nm, "canonical.py")
        || fs_name_eq(nm, "signer.py")     || fs_name_eq(nm, "brg_init.py")
        || fs_name_eq(nm, "host_seam.py")  || fs_name_eq(nm, "syskey")
        || fs_name_eq(nm, "runmod")        || fs_name_eq(nm, "govtree");
}

static int check_body_read(void) {
    /* after write-once (self-a present) and remove (self-b gone): record, founding-pack, self-a are the
     * body's OWN required files; any staged content (gate/runmod/govtree) is accepted; anything else is
     * UNEXPECTED and reds the check (L14 — the location re-points to the current layout, the property held).
     * (C7 P3b-5a-ii: fs_walk surfaces full-width path names.) */
#ifdef PLANT_BODY_READ_GHOST
    /* the plant: a GHOST entry (a name in no expected set) is staged on the disk — the walk surfaces it,
     * the check trips `unexpected` and reds. This proves the unexpected-entry refusal can still fail (A1/A3). */
    fs_blob_write_once("ghost-entry", (const uint8_t *)"g", 1);
#endif
    char names[BODY_READ_WALK_MAX][BFS_NAME_MAX];
    int c = fs_walk(names, BODY_READ_WALK_MAX);
    int has_record = 0, has_pack = 0, has_self_a = 0, has_self_b = 0, unexpected = 0;
    for (int i = 0; i < c; i++) {
        if (fs_name_eq(names[i], "record")) { has_record = 1; }
        else if (fs_name_eq(names[i], "founding-pack")) { has_pack = 1; }
        else if (fs_name_eq(names[i], "self-a")) { has_self_a = 1; }
        else if (fs_name_eq(names[i], "self-b")) { has_self_b = 1; }
        else if (body_read_is_staged_content(names[i])) { /* known staged content — accepted */ }
        else { unexpected = 1; }
    }
    return has_record && has_pack && has_self_a && !has_self_b && !unexpected;
}

static int check_founding_pack_read(void) {
    uint32_t plen = 0, pcrc = 0; int match = 0;
    int r = fs_founding_pack_read(&plen, &pcrc, &match);
    /* print for the acceptance cross-check against the real founding-pack.json's length + crc. */
    serial_puts("PACK: len=0x"); serial_puthex32(plen);
    serial_puts(" crc=0x"); serial_puthex32(pcrc); serial_puts("\n");
    return r == 0 && match;
}

int disk_selfcheck(void) {
    int rp = check_record_pen();
    int wo = check_atomic_write_once();
    int rm = check_remove();
    int br = check_body_read();
    int fp = check_founding_pack_read();

    serial_puts(rp ? "CHECK RECORD-PEN: PASS\n"        : "CHECK RECORD-PEN: FAIL\n");
    serial_puts(wo ? "CHECK ATOMIC-WRITE-ONCE: PASS\n" : "CHECK ATOMIC-WRITE-ONCE: FAIL\n");
    serial_puts(rm ? "CHECK REMOVE: PASS\n"            : "CHECK REMOVE: FAIL\n");
    serial_puts(br ? "CHECK BODY-READ: PASS\n"         : "CHECK BODY-READ: FAIL\n");
    serial_puts(fp ? "CHECK FOUNDING-PACK-READ: PASS\n": "CHECK FOUNDING-PACK-READ: FAIL\n");

    /* C7 P3b-5a-ii — the /rec/ namespace acts at caller-named paths (A2-A5), on the freshly-mounted
     * record disk. Prints its own CHECK NS-* + NS-ACTS lines; NOT folded into the ACTS return above. */
    (void)serve_ns_selfcheck();

    return rp && wo && rm && br && fp;
}

int disk_verify_persisted(void) {
    /* the REBOOT path: a prior boot appended record #0 and wrote self-a; confirm they survived. */
    struct bfs_entry *rec = fs_find("record");
    uint8_t back[256]; uint32_t blen = 0;
    int rok = rec != 0
              && fs_record_read(rec->start_sector, back, sizeof(back), &blen) == 0
              && blen == str_len(DISK_RECORD0) && mem_eq(back, DISK_RECORD0, blen);

    struct bfs_entry *e = fs_find("self-a");
    uint8_t b2[128]; uint32_t l2 = 0;
    int bok = e != 0 && fs_read_entry(e, b2, sizeof(b2), &l2) == 0
              && l2 == str_len(DISK_BLOB_SELF_A) && mem_eq(b2, DISK_BLOB_SELF_A, l2);

    serial_puts(rok ? "PERSISTED: RECORD OK\n" : "PERSISTED: RECORD FAIL\n");
    serial_puts(bok ? "PERSISTED: BLOB OK\n"   : "PERSISTED: BLOB FAIL\n");
    return rok && bok;
}
