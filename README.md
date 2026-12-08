# JoyIT_MotoPi

Python library for controlling the **Joy-IT RB-Moto3** motor/servo expansion board on a Raspberry Pi. The board uses a **PCA9685 16-channel, 12-bit PWM controller** connected via I²C. The library provides access to the PWM channels, a shared frequency setting, raw PWM counter values and microsecond pulse generation.

This implementation communicates directly with the controller through `smbus2` and uses `gpiozero` for the optional board-enable GPIO. **It does not require Adafruit CircuitPython PCA9685.** The included servo example uses `adafruit-circuitpython-motor`, which is a separate package.

## Requirements

- Raspberry Pi with Python **3.9 or later** and the I²C and SPI interface enabled.
- Joy-IT RB-Moto3 connected to the appropriate Raspberry Pi GPIO/I²C interface.
- Python packages: `smbus2`, `spidev`, `gpiozero` and `adafruit-circuitpython-motor` (declared in `pyproject.toml`).
- The Linux user must have access to the I²C device, the SPI device and the configured GPIO pin.

Enable I²C using `sudo raspi-config` (Interface Options → I2C), then reboot if prompted.

>[!Note]
> BCM GPIO 7 is also SPI0 CE1. Enabling SPI via `raspi-config` (`dtparam=spi=on`) activates **two** chip selects, so the kernel claims GPIO 7 as CE1. Enable SPI with a single chip select instead, see [Raspberry Pi SPI setup](#raspberry-pi-spi-setup). If GPIO 7 is still claimed by SPI, `MotoPi` raises a `RuntimeError` (or a `RuntimeWarning` if the GPIO backend took the pin over anyway) that explains the fix.

## Installation

You can install this library from PyPI. To install it for the current user on your Raspberry Pi, use the following command:

```bash
pip install JoyIT-MotoPi
```

Install library into virtual environment:
```bash
python -m venv --system-site-packages env
source env/bin/activate
pip install JoyIT-MotoPi
```

## API reference

| API | Description |
| --- | --- |
| `MotoPi(...)` | Open the PWM controller and initialize its channels. |
| `motopi.frequency` | Read or set the frequency shared by all 16 PWM outputs, in Hz. |
| `motopi.channels[index]` | Get a channel (`0` through `15`); slices are also supported. |
| `channel.duty_cycle` | Read/set a 16-bit duty-cycle value, from `0` (off) to `65535` (fully on). |
| `channel.frequency` | Read-only shared frequency; cannot be changed per channel. |
| `motopi.set_pwm(channel, on, off)` | Write raw PWM on/off counter values (0–4095; `0x1000` is a special full-on/full-off flag). |
| `motopi.write_microseconds(channel, duration)` | Set the high pulse duration in µs at the current PWM frequency; `0` turns the channel off. |
| `motopi.all_off()` | Turn off all outputs. |
| `motopi.adc` | Analog inputs A0–A3 (`MotoPiADC`); the SPI device is opened on first access. |
| `adc.read(channel)` | Raw 10-bit value (0–1023) of input `0`–`3` (A0–A3). |
| `adc.read_voltage(channel)` | Input voltage in V, relative to `vref` (3.3 V). |
| `adc.read_all()` | Raw values of A0–A3 as a list. |
| `motopi.reset()` | Reinitialize the controller and clock selection; turns all channels off. |
| `motopi.deinit()` / `motopi.close()` | Turn outputs off and release resources. |

>[!Note]
> Prefer the `with MotoPi(...) as motopi:` form: it calls `deinit()` when the block ends, including on exceptions. Without a context manager, call `motopi.close()` explicitly. When the library opens the I²C bus itself, it closes that bus; when you pass an existing bus object, it leaves ownership of that bus with the caller.

## Analog inputs (A0–A3)

The analog inputs are read by an **MCP3004** 10-bit ADC (4 channels) on **SPI bus 0, chip select 0** (CE0 = BCM GPIO 8, physical pin 24), with a 3.3 V reference.

### Raspberry Pi SPI setup

The ADC only needs CE0 (GPIO 8). Enable SPI with **one** chip select, so that the kernel leaves BCM GPIO 7 (SPI0 CE1) free for the board enable output. Add both lines to `/boot/firmware/config.txt` (`/boot/config.txt` on older systems) and reboot:

```bash
dtparam=spi=on
dtoverlay=spi0-1cs
```

Check after the reboot: only `/dev/spidev0.0` may exist, **not** `/dev/spidev0.1`.

```bash
ls /dev/spidev*
```

See `example/adc_example.py`. Unconnected inputs float and may return arbitrary values.

If the board is enabled elsewhere, `MotoPiADC(bus=0, device=0, max_speed_hz=1_000_000, vref=3.3)` can also be used on its own (as a context manager or with `close()`).

## License and attribution

See [LICENSE](LICENSE). Portions of the implementation are adapted from the [Adafruit CircuitPython PCA9685 library](https://github.com/adafruit/Adafruit_CircuitPython_PCA9685); the corresponding copyright and MIT license notices are retained in the source files.

## Links

- [Adapted repository](https://github.com/adafruit/Adafruit_CircuitPython_PCA9685)
- [GitHub repository](https://github.com/joy-it/JoyIT_MotoPi)
- [Joy-IT](https://joy-it.net/)

## AI assistance disclosure

AI tools were used to assist with parts of the code, code review, example sketches, and documentation AI-assisted tools were used in parts of this library's development, including code implementation, code review, example sketches, and documentation. All AI-assisted content has been reviewed, verified, and tested on target hardware by our engineering team prior to release. This software is provided under the terms and warranty disclaimers of the repository's license.