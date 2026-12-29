# The Linux test image (CLAUDE.md Rule 0b): GCC 14 and Python 3.11 on Debian.
# [OS] linux - the image the tests run in on Linux; windows: Docker Desktop (on WSL 2) runs it;
#      macos: Docker Desktop runs it too (a native macOS run is still to be set up - a gap, 35.17).
# Built by tools/linux/linux_check.py, which copies files/requirements.txt beside this file first.
# No keys, tokens or passwords here or in the image (Rule 0).
FROM gcc:14

RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv python3-pip git \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /tmp/requirements.txt
RUN python3 -m venv /opt/venv \
 && /opt/venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt

ENV PATH=/opt/venv/bin:$PATH
WORKDIR /work
