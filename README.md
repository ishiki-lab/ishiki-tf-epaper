# ishiki-tf-epaper

Reads connected Tinkerforge bricklet sensors and displays their metrics, along with the host name, timestamp, and network interfaces, on a Tinkerforge E-Paper 296x128 Bricklet.

## Building the Container Image

### Podman (recommended)

Use [build-podman.sh](build-podman.sh) with [Containerfile](Containerfile) to build and push a multi-architecture manifest (`linux/arm64,linux/amd64` by default):

```bash
chmod +x build-podman.sh
./build-podman.sh
```

To build a single local image for the current host architecture without pushing:

```bash
podman build -t docker.io/ishikilab/ishiki-tf-epaper:0.0.1 -f Containerfile .
```

> **Note on `linux/arm/v7` and `linux/arm/v6`:**
> - `python:3.11-slim-bookworm` does not publish a `linux/arm/v6` image (Raspberry Pi Zero 1 / W). Use a Raspberry Pi Zero 2 W running 64-bit Raspberry Pi OS (`linux/arm64`) or 32-bit OS (`linux/arm/v7`).
> - To cross-build `linux/arm/v7` on Apple Silicon with Podman Machine, register `arm` binfmt emulation in the Podman VM first, then add `linux/arm/v7` to `PLATFORMS` in `build-podman.sh`:
>   ```bash
>   podman run --privileged --rm docker.io/tonistiigi/binfmt --install arm
>   ```

### Docker (`buildx`)

Use [build.sh](build.sh) with [Dockerfile.debian](Dockerfile.debian) to create a `buildx` builder and push multi-architecture images:

```bash
chmod +x build.sh
./build.sh
```

## Running on Raspberry Pi Zero (Podman Compose)

[run-podman.sh](run-podman.sh) starts both `brickd` and `tfepaper` in detached mode using [podman-compose.yaml](podman-compose.yaml). It works with either `podman-compose` or `podman compose`:

```bash
chmod +x run-podman.sh
./run-podman.sh
```

To build the `tfepaper` image locally on the Raspberry Pi before starting:

```bash
./run-podman.sh --build
```

Useful management commands:

```bash
# View e-paper service logs
podman logs -f tfepaper

# Stop the stack
podman-compose -f podman-compose.yaml down
```

### Docker Compose

[run.sh](run.sh) starts both `brickd` and `tfepaper` in detached mode using [docker-compose.yaml](docker-compose.yaml) (supporting both `docker compose` and `docker-compose`):

```bash
chmod +x run.sh
./run.sh
```

### Raspberry Pi HAT Zero Brick Notes

The Tinkerforge **HAT Zero Brick** communicates over SPI and GPIO rather than USB:

1. **Enable SPI on the Raspberry Pi** (`sudo raspi-config` → *Interface Options* → *SPI*, or add `dtparam=spi=on` to `/boot/firmware/config.txt` and reboot) and verify `/dev/spidev0.0` exists.
2. **Run Podman with hardware access**: Rootless Podman may not have permission to open `/dev/spidev0.0` and `/dev/gpiochip*`. Run with `sudo ./run-podman.sh` (or ensure your user is in the `spi` and `gpio` groups).
3. **Check `brickd` detection**:
   ```bash
   sudo podman logs brickd
   ```
   If `brickd` is already installed and running natively on the host (`systemctl status brickd`), stop the containerized `brickd` (or disable the host `brickd`) so only one instance binds port `4223` and the SPI device.
