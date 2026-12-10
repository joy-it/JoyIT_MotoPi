
class MotoPi_ADC:
    """
    Read the analog inputs A0-A3 of the Joy-IT RB-Moto3.

    :param spi: an already opened spidev.SpiDev compatible object; it is not closed by this class
    :param int max_speed_hz: SPI clock in Hz (default: 1_000_000, at most 3_600_000)
    """

    CHANNELS = 4
    RESOLUTION = 1024
    MAX_VALUE = RESOLUTION - 1
    VOLTAGE_REF = 3.3

    def __init__(self, bus=0, device=0, max_speed_hz: int = 1_000_000, spi=None):
        if not 10_000 <= max_speed_hz <= 3_600_000:
            raise ValueError("max_speed_hz must be between 10 kHz and 3.6 MHz")
        self._max_speed_hz = max_speed_hz
        self._closed = False
        self._owns_spi = spi is None
        if spi is None:
            from spidev import SpiDev
            spi = SpiDev()
            try:
                spi.open(bus, device)
                spi.mode = 0
                spi.max_speed_hz = max_speed_hz
            except Exception:
                spi.close()
                raise
        self._spi = spi

    def _check_channel(self, channel):
        """
        Check if channel parameter is valid

        :param channel: integer 0-3
        """
        if not isinstance(channel, int):
            raise TypeError("channel must be an int")
        if not 0 <= channel < self.CHANNELS:
            raise ValueError(f"channel must be between 0 and {self.CHANNELS - 1} (A0-A{self.CHANNELS - 1})")
        return channel

    def read(self, channel):
        """
        Read raw value of analog input.

        :param int channel: analog input 0-3 (A0-A3)
        """
        if self._closed:
            raise RuntimeError("ADC was already closed")
        channel = self._check_channel(channel)
        response = self._spi.xfer2([0x01, (0x08 | channel) << 4, 0x00])
        if len(response) != 3:
            raise RuntimeError("Incomplete SPI answer")
        return ((response[1] & 0x03) << 8) | response[2]


    def read_voltage(self, channel):
        """
        Read voltage of analog input

        :param int channel: analog input 0-3 (A0-A3)
        """
        return self.read(channel) * self.VOLTAGE_REF / self.RESOLUTION

    def read_all(self):
        """
        Read raw values of all analog inputs
        """
        return [self.read(channel) for channel in range(self.CHANNELS)]

    def close(self):
        "Close SPI device"
        if self._closed:
            return
        self._closed = True
        if self._owns_spi:
            self._spi.close()

    deinit = close

    def __enter__(self) -> "MotoPi_ADC":
        if self._closed:
            raise RuntimeError("ADC was already closed")
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()