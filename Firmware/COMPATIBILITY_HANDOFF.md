# RIO Replacement Firmware Compatibility Handoff

## Scope

This is the implementation contract for a replacement MCU/board that must behave like the original RIO application firmware from the host's perspective.

Required:

- Normal application USB device behavior.
- 64-byte EP2 command input and EP1 device-to-host report output.
- Riotypes 1 through 10 described below.
- Direct gun timing and output behavior.
- TLC/PWM and auxiliary output behavior.
- Input scanning, device-to-host reports, watchdog, ticket, keypad, and persistence behavior.

Not required:

- Binary compatibility with the HCS08 firmware.
- Original HCS08 bootloader implementation.
- Original flash command protocol, if the replacement can simulate update success.

## USB Identity

Use the original descriptors unless product policy requires different identity values.

- VID: `0x0c70`
- PID: `0x0780`
- USB version: `0x0101`
- Device version: `0x0000`
- EP0 max packet: 8 bytes
- One self-powered vendor-class interface
- Interface: class `0xff`, subclass `0x01`, protocol `0xff`
- EP1 IN: `0x81`, interrupt, 64 bytes, interval 1
- EP2 OUT: `0x02`, interrupt, 64 bytes, interval 1
- EP3 IN: `0x83` must remain declared in the configuration descriptor, but must stay inactive/NAK-only

### Exact Normal-Mode Descriptors

The replacement should return these descriptor bytes for normal application enumeration:

```text
Device (18 bytes):
12 01 01 01 00 00 00 08 70 0c 80 07 00 00 01 02 03 01

Configuration (39 bytes):
09 02 27 00 01 01 00 c0 05
09 04 00 00 03 ff 01 ff 05
07 05 81 03 40 00 01
07 05 02 03 40 00 01
07 05 83 03 40 00 01

HID-style report (46 bytes):
06 00 ff 09 01 a1 01 05 08 09 4b 15 00 25 01 75 01
95 04 91 02 75 01 95 04 91 03 05 09 19 01 29 02 75 01
95 02 81 02 75 01 95 06 81 03 c0
```

The interface is vendor class `0xff`, subclass `0x01`, protocol `0xff`, and uses string index 5. The configuration is self-powered (`bmAttributes=0xc0`). EP1, EP2, and EP3 descriptors are all present; only EP1 and EP2 are operational in application mode.

### Exact String Table

Return LANGID `0x0409` for string index 0. All other strings are standard USB string descriptors containing the following UTF-16LE text, including the trailing space in string 1:

| Index | Exact text |
|---:|---|
| 1 | `CMX Systems ` |
| 2 | `USB HID LED demo for HC9S08JM devices` |
| 3 | `V1.0LUSB HID LED demo for HC9S08JM devices` |
| 4 | `Default configuration` |
| 5 | `HID-LEDs` |

The original firmware initializes these strings into RAM before USB operation; a replacement may store them in flash or ROM, but must return identical UTF-16LE descriptors and indices.

## Packet Format

Every normal application transfer is 64 bytes:

```text
byte 0       riotype
bytes 1..2   little-endian msgid
bytes 3..62  msgdata[60]
byte 63      checksum
```

Checksum is the 8-bit additive sum of bytes 0 through 62, modulo 256. The checksum is stored at byte 63.

The original host normally sends `msgid=0`. Loopback echoes the received message ID.

RAM-equivalent buffers:

- OUT: `0x020f..0x024e`
- IN: `0x024f..0x028e`

The replacement may use different addresses, but must preserve the observable packet behavior.

## Terminology: Device-to-Host Reports

In this document, **device-to-host report** means any 64-byte packet sent on EP1 IN. “Telemetry” is retained as shorthand for this transport path, not as a statement that the payload is only analog or diagnostic data.

The two important report types are:

| Riotype | Protocol name | Actual content |
|---:|---|---|
| 1 | `DEVICE_STATUS` | Firmware/status state, ticket counts and flags, watchdog state, serial, user-data echo, mute state, and voltage/supervisory inputs |
| 2 | `DEVICE_INPUT` | Cabinet switch-input change counters, keypad inputs, ADC readings, spare input cells, and `userbyte` |

`DEVICE_INPUT` is therefore the primary switch/input report. It is not merely telemetry about the device. `DEVICE_STATUS` is the status report. Riotype 3 is a loopback report scheduled through the same EP1 path.

## Complete OUT Payload Layouts

All offsets in these tables are relative to `msgdata[0]` at complete packet byte 3. Bytes not listed are ignored by the original application and are normally zero or `0xff` according to the host's frame initialization.

### Type 1: DEVICE_CONTROL

| Offset | Size | Field |
|---:|---:|---|
| 0 | 1 | switch_period |
| 1 | 1 | status_period |
| 2 | 1 | userbyte |
| 3 | 1 | block_modes |
| 4 | 1 | bank_modes |
| 5 | 1 | wdog |
| 6 | 1 | ticket_msb1_2 |
| 7 | 1 | ticket_lsb1 |
| 8 | 1 | ticket_lsb2 |
| 9 | 1 | coinmeter |
| 10 | 1 | spichain_len |
| 11 | 1 | adc_cfg |
| 12 | 1 | userdata_setbytes |
| 13..16 | 4 | userdata3, userdata2, userdata1, userdata0 |
| 17 | 1 | audiomute |
| 18..59 | 42 | unused |

### Type 2: OUTPUT_CONTROL

| Offset | Size | Field |
|---:|---:|---|
| 0 | 1 | hicout |
| 1 | 1 | unused |
| 2 | 1 | block_hicout |
| 3 | 1 | bank_out |
| 4..11 | 8 | unused |
| 12 | 1 | pwm16_hi |
| 13 | 1 | pwm_16lo_15hi |
| 14 | 1 | pwm15_lo |
| 15 | 1 | pwm14_hi |
| 16 | 1 | pwm_14lo_13hi |
| 17 | 1 | pwm13_lo |
| 18 | 1 | pwm12_hi |
| 19 | 1 | pwm_12lo_11hi |
| 20 | 1 | pwm11_lo |
| 21 | 1 | pwm10_hi |
| 22 | 1 | pwm_10lo_9hi |
| 23 | 1 | pwm9_lo |
| 24 | 1 | pwm8_hi |
| 25 | 1 | pwm_8lo_7hi |
| 26 | 1 | pwm7_lo |
| 27 | 1 | pwm6_hi |
| 28 | 1 | pwm_6lo_5hi |
| 29 | 1 | pwm5_lo |
| 30 | 1 | pwm4_hi |
| 31 | 1 | pwm_4lo_3hi |
| 32 | 1 | pwm3_lo |
| 33 | 1 | pwm2_hi |
| 34 | 1 | pwm_2lo_1hi |
| 35 | 1 | pwm1_lo |
| 36..59 | 24 | unused |

The 24-byte stream at offsets 12..35 is sent in exactly that order, representing physical PWM15 down through PWM0.

### Type 3: LOOPBACK

| Offset | Size | Field |
|---:|---:|---|
| 0..59 | 60 | unused; msgid is echoed in the response header |

### Type 4: COINCOUNT_CLEAR

| Offset | Size | Field |
|---:|---:|---|
| 0..3 | 4 | serialID |
| 4..6 | 3 | globalcoincount |
| 7..59 | 53 | ignored |

The firmware ignores the entire command.

### Type 5: SERIAL_SET

| Offset | Size | Field |
|---:|---:|---|
| 0..3 | 4 | new_serialID bytes; DEVICE_STATUS reports the stored value big-endian |
| 4..13 | 10 | ASCII `RAWTHRILLS` |
| 14..59 | 46 | ignored |

### Type 6: WDOG_DISABLE

| Offset | Size | Field |
|---:|---:|---|
| 0..3 | 4 | serialID to compare with stored serial |
| 4..59 | 56 | ignored |

### Type 7: ENTER_BOOTLOADER

| Offset | Size | Field |
|---:|---:|---|
| 0..4 | 5 | ASCII `PROGM` or `PROGE` |
| 5..59 | 55 | ignored |

### Type 8: ONE_WIRE_CONTROL

The host source does not define a populated payload. The firmware ignores all 60 bytes.

### Type 9: GUN_SOLENOID_CONTROL

| Offset | Size | Field |
|---:|---:|---|
| 0..2 | 3 | gun 0 manual `[mode,pulse,period]` |
| 3..5 | 3 | gun 0 trigger |
| 6..8 | 3 | gun 0 reload |
| 9..11 | 3 | gun 0 grenade |
| 12..14 | 3 | gun 1 manual |
| 15..17 | 3 | gun 1 trigger |
| 18..20 | 3 | gun 1 reload |
| 21..23 | 3 | gun 1 grenade |
| 24 | 1 | gun 0 solenoid_cfg: 0 single, 1 dual |
| 25 | 1 | gun 1 solenoid_cfg: 0 single, 1 dual |
| 26..59 | 34 | unused, normally `0xff` |

Each slot is `[mode,pulse,period]`.

### Type 10: GUN_DUAL_SOLENOID_CONTROL

| Offset | Size | Field |
|---:|---:|---|
| 0 | 1 | gun number: 1 or 2 |
| 1 | 1 | message type: 0 manual, 1 trigger, 2 reload, 3 grenade |
| 2 | 1 | command count, host maximum 31 |
| 3..33 | 31 | packed waveform commands |
| 34..59 | 26 | unused |

Command format: bit 7 selects solenoid 2, bit 6 selects solenoid 1, bits 5..0 encode duration divided by four milliseconds.

## Complete IN Payload Layouts

All offsets below are relative to `msgdata[0]` at complete packet byte 3. The 16-bit packet message counter is in the packet header bytes 1..2.

### Type 1: DEVICE_STATUS

| Offset | Size | Field |
|---:|---:|---|
| 0 | 1 | userbyte |
| 1 | 1 | fwrev_lo = `0x19` |
| 2 | 1 | fwrev_hi = `0x80` |
| 3 | 1 | pcbrev |
| 4 | 1 | ticket_status |
| 5 | 1 | ticket_status1 / dispenser 0 low count |
| 6 | 1 | ticket_status2 / dispenser 1 low count |
| 7 | 1 | wdog_status |
| 8..11 | 4 | serialno, big-endian |
| 12..14 | 3 | global_coin, big-endian, always zero |
| 15 | 1 | voltage_detect |
| 16..19 | 4 | userdata3..userdata0 |
| 20 | 1 | audiomute |
| 21..59 | 39 | zero |

### Type 2: DEVICE_INPUT

| Offset | Size | Field |
|---:|---:|---|
| 0 | 1 | coin1_coin2 nibbles |
| 1 | 1 | bill_doorspare nibbles |
| 2 | 1 | test_service nibbles |
| 3 | 1 | volup_voldn nibbles |
| 4 | 1 | notch1_notch2 nibbles |
| 5 | 1 | start1_start2 nibbles |
| 6 | 1 | view1_view2 nibbles |
| 7 | 1 | view3_tunes nibbles |
| 8 | 1 | dashspare_unused; dash is high nibble |
| 9 | 1 | gear1_gear2 nibbles |
| 10 | 1 | gear3_gear4 nibbles |
| 11 | 1 | adc1_2_hi |
| 12 | 1 | adc3_4_hi |
| 13 | 1 | adc1_lo |
| 14 | 1 | adc2_lo |
| 15 | 1 | adc3_lo |
| 16 | 1 | adc4_lo |
| 17 | 1 | key1_key2 nibbles |
| 18..21 | 4 | spare1_8 |
| 22..37 | 16 | spare9_40 |
| 38 | 1 | userbyte |
| 39..59 | 21 | zero |

Each switch nibble is a four-bit press/change count. ADC value is `(high_nibble << 8) | low_byte`. Keypad values 0..11 identify a key; 15 means no key.

### Type 3: LOOPBACK

| Offset | Size | Field |
|---:|---:|---|
| 0..59 | 60 | zero; received msgid is echoed in the header |

## Timing

- Application tick: 1 kHz, one tick per 1 ms.
- Host input/status periods: units of 100 ms.
- `0x00` period: disabled.
- `0xff` period: request one immediate packet.
- Type-10 duration field: four milliseconds per encoded unit.
- Original SPI clock: 1.5 MHz.
- SPI: MSB-first, CPOL 0, CPHA 0.

## Normal Command Dispatch

| Type | Command | Required behavior |
|---:|---|---|
| 1 | DEVICE_CONTROL | Apply configuration and schedule device-to-host reports. |
| 2 | OUTPUT_CONTROL | Update HIC/bank staging, enqueue 24 PWM bytes, drain SPI0, pulse XLAT. |
| 3 | LOOPBACK | Echo msgid as IN riotype 3. |
| 4 | COINCOUNT_CLEAR | No-op; global coin count remains zero. |
| 5 | SERIAL_SET | Accept `RAWTHRILLS` factory command and store four-byte serial. |
| 6 | WDOG_DISABLE | Disable watchdog state only when supplied serial matches stored serial. |
| 7 | ENTER_BOOTLOADER | Accept `PROGM`/`PROGE`; simulate update mode/restart if required. |
| 8 | ONE_WIRE_CONTROL | No-op. |
| 9 | GUN_SOLENOID_CONTROL | Legacy direct gun state/timing path. |
| 10 | GUN_DUAL_SOLENOID_CONTROL | Active dual-solenoid waveform path. |
| >10 | Unsupported | Ignore and produce no response. |

Invalid checksum or malformed input must not be dispatched as a valid command. The original retries integrity validation, then drops the command without an error packet.

## DEVICE_CONTROL

Payload starts at `msgdata[0]`:

| Offset | Field | Behavior |
|---:|---|---|
| 0 | switch_period | `DEVICE_INPUT` report period; `0xff` requests one immediate input report. |
| 1 | status_period | `DEVICE_STATUS` report period; `0xff` requests one immediate status report. |
| 2 | userbyte | Gun command gate; valid gun API uses `1`. |
| 3 | block_modes | HIC block and `DEVICE_INPUT` spare/notch/keypad gates. |
| 4 | bank_modes | Bank outputs and `DEVICE_INPUT` alternate-spare gates. |
| 5 | wdog | Watchdog/bone timeout; bit 7 clears watchdogged state. |
| 6 | ticket_msb1_2 | Ticket high bits, absolute/set flags, polarity. |
| 7 | ticket_lsb1 | Dispenser 0 low count byte. |
| 8 | ticket_lsb2 | Dispenser 1 low count byte. |
| 9 | coinmeter | Two packed coinmeter increments. |
| 10 | spichain_len | Auxiliary SPI chain length; host default is zero. |
| 11 | adc_cfg | ADC enable and hysteresis disable bits. |
| 12 | userdata_setbytes | Bit 7 requests NVRAM write; low bits select inclusive byte index. |
| 13..16 | userdata3..0 | Four user-data bytes. |
| 17 | audiomute | Bits 0 and 1 control mute outputs. |

Configuration changes are applied by the main task, not the USB ISR.

## Device-to-Host Report Scheduling

Every device-to-host report is built as a zero-filled 64-byte packet, assigned an incrementing 16-bit counter, populated, checksummed, and sent on EP1 IN.

Scheduling priority:

1. Loopback pending.
2. Status pending.
3. Input-change pending.

Report-pending flags are coalesced. A valid command does not automatically imply a response.

### DEVICE_STATUS, riotype 1

Important fields:

- 3: userbyte
- 4..5: firmware version `0x8019` in the original
- 6: PCB revision
- 7..9: ticket status/counts
- 10: watchdog status
- 11..14: big-endian serial number
- 15..17: global coin count, always zero in original
- 18: voltage/supervisory detect bits
- 19..22: user-data echo
- 23: audio mute/output state
- 42..62: zero

### DEVICE_INPUT, riotype 2

This is the primary cabinet input report. It contains packed switch-input change counters, ADC values, keypad values, spare input cells, and `userbyte`. The complete byte layout is listed above; preserve its block/bank gating and 12-bit ADC packing.

### LOOPBACK, riotype 3

Echo the received msgid. The original schedules this through the same EP1 device-to-host report path.

## OUTPUT_CONTROL / TLC

`msgdata[12..35]` is the complete 24-byte PWM stream, corresponding to 16 12-bit channels packed in descending physical order:

```text
PWM15, PWM14, ... PWM1, PWM0
```

Stage the local three-byte output image before the PWM transfer:

- `hicout` byte 0:
  - bits 0..2 -> staging byte 1 bits 5..7
  - bits 3..7 -> staging byte 2 bits 0..4
- `block_hicout` byte 2 -> staging byte 0 through `block_modes`.
- `bank_out` byte 3 -> staging byte 1 bits 0..4 through `bank_modes`.

Transfer sequence:

1. Enqueue the 24 PWM bytes on SPI0/channel 0.
2. Drain the complete frame.
3. Pulse XLAT on PTE7.
4. Keep PTE3 at the original idle level; it is not transfer-pulsed.

Do not route the PWM frame through the auxiliary SPI channel.

## Direct Gun Paths

### Type 9

Two 12-byte gun records contain four `[mode,pulse,period]` slots:

```text
manual, trigger, reload, grenade
```

Each slot becomes a five-byte table record:

```text
+0 mode
+1/+2 2*pulse, big-endian
+3/+4 2*period, big-endian
```

`0xff` skips the entire slot. Manual mode `1/2/3` selects corresponding waveform dispatch. Event slots use mode 0 disabled, mode 1 rising-edge activation, and modes 2/3 level activation.

The final two payload bytes are `solenoid_cfg[0]` and `solenoid_cfg[1]`: `0` selects single-solenoid behavior and `1` selects dual-solenoid behavior. Host-generated values are only 0/1.

Type 9 uses direct PTA driver outputs, not TLC/SPI.

Direct gun selector mapping:

| Selector | PTA bit |
|---|---|
| `(0,0)` | PTA3, `0x08` |
| `(0,1)` | PTA1, `0x02` |
| `(1,0)` | PTA2, `0x04` |
| `(1,1)` | PTA0, `0x01` |

### Type 10

Payload:

- byte 0: gun number 1 or 2
- byte 1: message type 0..3
- byte 2: command count, maximum 31
- bytes 3 onward: packed commands

Command packing:

```text
bit 7: solenoid 2
bit 6: solenoid 1
bits 5..0: duration in four-millisecond units
```

Type 10 initializes a 300-tick gate, writes phase records, and is stepped by the 1 ms tick state machine. Each phase selects two direct solenoid outputs and a duration. At phase completion the segment index and counter are cleared, both selected outputs are cleared, and the channel state returns to zero. A nonzero table-A mode can restart/preserve a pattern; modes below 2 clear the table-A entry after the final phase. Type 10 does not use TLC/SPI.

## Persistence

- User-data primary page: `0xd000..0xd1ff`.
- User-data shadow page: `0xd200..0xd3ff`.
- RAM work image: `0x0783..0x0982`.
- Factory serial: `0xd400..0xd403`.

User-data write sequence:

1. Receive DEVICE_CONTROL with `userdata_setbytes` bit 7.
2. Copy primary page to RAM work image.
3. Overlay bytes selected by the low three bits of `userdata_setbytes`.
4. After the 100-tick serialization guard, erase/program the shadow page.
5. Erase/program the primary page.
6. Clear the pending flag and restart the guard.

The original has no proven atomic commit marker or startup shadow-page recovery. A replacement may improve durability if strict failure emulation is not required.

Serial programming is factory-only: riotype 5 plus `RAWTHRILLS` magic. Normal firmware reports the serial through DEVICE_STATUS; it has no ordinary direct flash-read command.

## USB Control Requests

Supported normal behavior:

- Device GET_STATUS.
- SET_ADDRESS.
- GET_DESCRIPTOR for device/config/string.
- GET_CONFIGURATION.
- SET_CONFIGURATION values 0 or 1.
- Endpoint CLEAR_FEATURE(ENDPOINT_HALT).
- Vendor/class report descriptor request.
- GET_IDLE/SET_IDLE storage; idle value has no device-to-host report effect.

GET_REPORT/SET_REPORT channel records are inactive in the original and resolve to error/stall behavior.

The normal host library uses 100 ms read/write timeouts for EP1/EP2. After a simulated bootloader transition, the replacement should disconnect or otherwise complete the expected restart transition and re-enumerate as the normal application device.

## DEVICE_CONTROL Bit Semantics

Exact masks required by the application:

- `wdog` bit 7 clears the watchdogged state; bits 0..5 encode the bone timeout in 5-second units at the host API and 50 ms units in the firmware timer conversion.
- `ticket_msb1_2` bit 7 requests an absolute/set operation for dispenser 0; bit 6 does the same for dispenser 1; bit 4 selects shared ticket polarity; bits 3..2 are dispenser-0 count bits 9..8; bits 1..0 are dispenser-1 count bits 9..8.
- `adc_cfg`: bit 0 disables ADC1 hysteresis, bit 1 disables ADC1, bit 2 disables ADC2 hysteresis, bit 3 disables ADC2, bit 4 disables ADC3 hysteresis, bit 5 disables ADC3, bit 6 disables ADC4 hysteresis, bit 7 disables ADC4.
- `block_modes`: bit 0..3 gate block-HIC and spare groups; bit 4 gates the alternate spare input bank; bits 4/5 suppress notch nibbles in the `DEVICE_INPUT` report; bits 2/3 suppress keypad 2/1 nibbles.
- `bank_modes`: bit 4 selects alternate spare1..8 cells; bits 3,2,1,0 suppress spare9..16, spare17..24, spare25..32, and spare33..40 respectively in the `DEVICE_INPUT` report.

Ticket counts are 10-bit values. The low bytes are `ticket_lsb1`/`ticket_lsb2`; the high bits are packed in `ticket_msb1_2`. Valid sensor edges decrement the selected count and request a `DEVICE_STATUS` report. A 50-tick settle timer prevents repeated decrements.

## Complete Device-to-Host Report Map

All offsets below are offsets within `msgdata`, after the three-byte packet header.

### DEVICE_STATUS, riotype 1

| Offset | Field |
|---:|---|
| 0 | userbyte |
| 1..2 | firmware version low/high: `0x19,0x80` |
| 3 | PCB revision |
| 4 | ticket status: empty/overflow/high count bits |
| 5 | dispenser-0 count low |
| 6 | dispenser-1 count low |
| 7 | watchdog status: `0x80` reset, `0x40` received, `0x08` expired |
| 8..11 | big-endian serial number |
| 12..14 | global coin count, always zero in original |
| 15 | voltage-detect bits, bank4/PTG3 input cluster |
| 16..19 | userdata3..0 |
| 20 | audiomute/output state |
| 21..59 | zero |

### DEVICE_INPUT, riotype 2

| Offset | Field and source |
|---:|---|
| 0 | coin1/coin2 nibbles |
| 1 | bill/door nibbles |
| 2 | test/service nibbles |
| 3 | volup/voldn nibbles |
| 4 | notch1/notch2 nibbles, block-gated |
| 5 | start1/start2 nibbles |
| 6 | view1/view2 nibbles |
| 7 | view3/tunes nibbles |
| 8 | dash high nibble |
| 9 | gear1/gear2 nibbles |
| 10 | gear3/gear4 nibbles |
| 11 | ADC1/ADC2 high nibbles |
| 12 | ADC3/ADC4 high nibbles |
| 13 | ADC1 low byte |
| 14 | ADC2 low byte |
| 15 | ADC3 low byte |
| 16 | ADC4 low byte |
| 17 | keypad1/keypad2 nibbles; 0..11 key, 15 none |
| 18..21 | spare1..8; bank bit 4 selects alternate cells |
| 22..37 | spare9..40; bank bits 0..3 suppress groups |
| 38 | userbyte |

The packet header occupies offsets 0..2 of the complete 64-byte packet, so these fields appear at complete-packet offsets 3..41.

ADC channels are AD8/PTD0, AD4/PTB4, AD10/PTD3, and AD11/PTD4. Firmware averages 1..4 samples, applies a five-count deadband, and reports 12-bit values as high nibble plus low byte.

## New-PCB Pin and Peripheral Map

| Function | Original signal |
|---|---|
| Input bus | PTFD bits 0..5 and 7, plus PTC6 as sample bit 5 |
| Input bank 0 OE | PTD5, active low |
| Input bank 1 OE | PTD6, active low |
| Input bank 2 OE | PTD7, active low |
| Input bank 3 OE | PTG2, active low |
| Input bank 4 OE | PTG3, active low; COM-inverted voltage/supervisory inputs |
| TLC SIN | PTE5 |
| TLC SCLK | PTE6 |
| TLC XLAT | PTE7 |
| TLC BLANK/OE | PTE3, held high by original firmware |
| Auxiliary SPI select | PTD2 |
| Auxiliary SPI latch/select | PTB3 |
| Direct gun outputs | PTA3, PTA1, PTA2, PTA0 per selector table above |
| 74HC595 output chain | three bytes, staging `0x03c5..0x03c7` |

Original input banks use 74HCT244 devices. The TLC outputs are buffered by 74AC540 inverters and drive DMN2041 gates. Preserve effective polarity, not just MCU logical polarity.

## Input Bank Routing

The exact sampled bus routing is:

| Bank / OE | PTF0 | PTF1 | PTF2 | PTF3 | PTF4 | PTC6 / bit 5 | PTF7 / bit 6 | PTF5 / bit 7 |
|---|---|---|---|---|---|---|---|---|
| 0 / PTD5 | notch1 | COIN1 | COIN2 | BILL | VOL_DN | VOL_UP | SERVICE | TEST |
| 1 / PTD6 | notch2 | DOOR | unused | unused | VIEW3 | VIEW2 | VIEW1 | unused |
| 2 / PTD7 | START1 | START2 | GEAR1 | GEAR2 | DASH | TUNES | GEAR4 | GEAR3 |
| 3 / PTG2 | spare1 | spare2 | spare3 | spare4 | spare8 | spare7 | spare6 | spare5 |
| 4 / PTG3 | volt1 | volt2 | volt3 | volt4 | unused | volt6/7 aggregate | unused | volt5 |

PTF6 is not connected to the sampled bus. Banks 0..3 are active-high data; bank 4 is COM-inverted.

The normal switch cells are:

| Input | Bank/line |
|---|---|
| COIN1, COIN2, BILL, VOL_DN, VOL_UP, SERVICE, TEST | bank 0 |
| DOOR, VIEW1, VIEW2, VIEW3 | bank 1 |
| START1, START2, GEAR1..4, DASH, TUNES | bank 2 |
| spare1..8 | bank 3 |
| voltage1..7 | bank 4 |

Banks 0..3 are active-high sampled inputs. Bank 4 is COM-inverted and supplies voltage inputs for `DEVICE_STATUS`. Input counters are four-bit saturating press/change counts; the debounce history and edge detector request a `DEVICE_INPUT` report.

Voltage input mapping is exact: `DEVICE_STATUS` `voltage_detect` bit 0 comes from voltage cell 7 (`0x037e`), bit 1 from cell 6 (`0x037d`), through bit 6 from cell 1 (`0x0378`). The two aggregate voltage cells are generated from bus masks `0x22` and `0x23`.

## Packet I/O Signal Mapping

### HIC and Local Output Bits

The firmware always shifts a complete 24-bit image through the three 74HC595 devices. This is a downstream hardware frame, not a 24-output USB register. USB directly supplies only the fields listed below; other shift-register bits are produced by ticket/watchdog/cabinet state or are not resolved by the available evidence.

The eight host HIC outputs map one-to-one by logical index:

| Host signal | Packet bit | Staging bit |
|---|---:|---:|
| HIC_OUT1 | `hicout` bit 0 | `0x03c6` bit 5 |
| HIC_OUT2 | `hicout` bit 1 | `0x03c6` bit 6 |
| HIC_OUT3 | `hicout` bit 2 | `0x03c6` bit 7 |
| HIC_OUT4 | `hicout` bit 3 | `0x03c7` bit 0 |
| HIC_OUT5 | `hicout` bit 4 | `0x03c7` bit 1 |
| HIC_OUT6 | `hicout` bit 5 | `0x03c7` bit 2 |
| HIC_OUT7 | `hicout` bit 6 | `0x03c7` bit 3 |
| HIC_OUT8 | `hicout` bit 7 | `0x03c7` bit 4 |

`block_hicout` uses `block_modes` gates and maps to staging byte `0x03c5`: block bits 6,7,4,5,2,1,0 map to staging bits 2,3,0,1,7,6,5 respectively. `bank_out` bits 4..0 map to staging byte `0x03c6` bits 4..0 through `bank_modes` bits 0..4.

Ticket outputs use staging byte `0x03c5` bits 0 and 1 for dispenser 0 and dispenser 1. Mute is represented by `audiomute` and its corresponding output state. The three staging bytes are sent through the 74HC595 chain in order `0x03c7`, `0x03c6`, `0x03c5`.

### PWM Signals

The 24-byte OUTPUT_CONTROL stream maps directly with no firmware channel permutation: `pwm16_*` is physical PWM15/TLC OUT15, through `pwm1_*` as physical PWM0/TLC OUT0. The TLC outputs feed the 74AC540 inverter and then DMN2041 gates; preserve the resulting electrical polarity.

### Other Packet Signals

- DEVICE_INPUT keypad nibbles come from auxiliary SPI-return values, not the 74HCT244 switch banks. Keypad1 and keypad2 are values 0..11, with 15 meaning no key.
- ADC1 = AD8/PTD0, ADC2 = AD4/PTB4, ADC3 = AD10/PTD3, ADC4 = AD11/PTD4. Their 12-bit values occupy INPUT offsets 11..16.
- DEVICE_STATUS `voltage_detect` is the COM-inverted PTG3 bank, not a game-switch bank.
- Gun outputs use the PTA selector table in the Direct Gun section and do not use TLC.

### 74HC595 Exposure Matrix

| Shift-register byte/bit | Known source | USB exposure |
|---|---|---|
| `0x03c5` bit 0 | ticket dispenser 0 state machine | indirect: DEVICE_CONTROL ticket fields |
| `0x03c5` bit 1 | ticket dispenser 1 state machine | indirect: DEVICE_CONTROL ticket fields |
| `0x03c5` bits 2,3 | corresponding block/state-machine branch | not independently exposed |
| `0x03c5` bits 5,6,7 | `block_hicout` bits 2,1,0 through `block_modes` | indirect, gated |
| `0x03c5` bit 4 | no reliable source identified | not exposed |
| `0x03c6` bits 0..4 | `bank_out` bits 0..4 through `bank_modes` | direct, gated |
| `0x03c6` bits 5..7 | `hicout` bits 0..2 | direct |
| `0x03c7` bits 0..4 | `hicout` bits 3..7 | direct |
| `0x03c7` bits 5..7 | no reliable source identified | not exposed |

The block mapping also uses `block_hicout` bits 6,7,4,5 into `0x03c5` bits 2,3,0,1 respectively; those positions overlap state-controlled/ticket-controlled behavior and must be validated against the original board logic before assigning connector names. The firmware confirms the bit image and transfer order, but not a complete connector/load/net mapping for every 74HC595 output. Probe the original board or obtain the schematic before finalizing replacement labels and active polarity.

## Watchdog and Ticket Output Details

- Watchdog status bits are packed into DEVICE_STATUS byte 10 as reset `0x80`, received/bone `0x40`, and expired/dude `0x08`.
- Watchdog disable requires a four-byte serial match with the stored factory serial.
- Ticket dispenser counts are 10-bit and decrement on configured sensor transitions.
- Ticket output staging uses `0x03c5` bits 0 and 1, then the 74HC595 chain.
- Ticket settle time is 50 ms.
- Empty and overflow states are reflected in `DEVICE_STATUS` ticket bits and request a status report.

## Reset and Recovery

```text
reset/brownout
  -> reset vector
  -> boot validity check
     -> bootloader/update mode, or
     -> stack/RAM copy, clock, RTC, SPI, USB init
  -> main task + 1 kHz tick ISR
  -> USB SET_CONFIGURATION
  -> EP2 DMA command input
  -> command dispatch
```

Low-voltage detection enters a safe STOP path. USB reset reinitializes endpoint state. Endpoint halt clear removes the ECB stall flag and BDT control state. Unsupported commands and failed checks do not generate protocol error packets.

## Acceptance Tests

- Enumerate and compare descriptors byte-for-byte.
- Send valid and invalid checksums; confirm valid dispatch and invalid drop.
- Test riotypes 1 through 10 and unsupported values.
- Verify loopback msgid echo.
- Verify periodic and immediate `DEVICE_STATUS`/`DEVICE_INPUT` reports.
- Verify report priority and coalescing under simultaneous pending flags.
- Verify PWM byte order, SPI mode/rate, complete drain, and XLAT pulse.
- Verify type-9 mode, edge, level, pulse, period, and `0xff` behavior.
- Verify type-10 solenoid flags, duration conversion, completion, and output clear.
- Verify user-data writes for selector values 0 and 3, delayed commit, reset persistence, and serial status reporting.
- Verify USB reset, endpoint halt, CLEAR_FEATURE, reconnect, and malformed setup requests.
- Verify watchdog, ticket, ADC, keypad, mute, and input-bank gating.
- Verify all input-bank line mappings and active-level behavior on the new PCB.
- Verify direct gun PTA selector polarity and TLC/74AC540/DMN2041 effective polarity under load.

