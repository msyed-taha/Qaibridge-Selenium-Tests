# Test-runner image: Python + Selenium + Google Chrome (headless) + a matching ChromeDriver.
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# On x86_64 (the EC2 Jenkins host) install Google Chrome stable and the newest ChromeDriver
# for the same Chrome major version. Google publishes no Linux ARM build of
# Chrome, so on ARM machines (local runs on Apple Silicon) Debian's Chromium is used.
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl unzip \
 && if [ "$(dpkg --print-architecture)" = "amd64" ]; then \
      curl -fsSL -o /tmp/chrome.deb https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb \
      && apt-get install -y --no-install-recommends /tmp/chrome.deb \
      && major="$(google-chrome --version | grep -oE '[0-9]+' | head -1)" \
      && driver="$(curl -fsSL "https://googlechromelabs.github.io/chrome-for-testing/LATEST_RELEASE_${major}")" \
      && curl -fsSL -o /tmp/chromedriver.zip "https://storage.googleapis.com/chrome-for-testing-public/${driver}/linux64/chromedriver-linux64.zip" \
      && unzip -q /tmp/chromedriver.zip -d /tmp \
      && install -m 0755 /tmp/chromedriver-linux64/chromedriver /usr/local/bin/chromedriver \
      && ln -s /usr/bin/google-chrome /usr/local/bin/chrome-browser; \
    else \
      apt-get install -y --no-install-recommends chromium chromium-driver \
      && ln -s /usr/bin/chromedriver /usr/local/bin/chromedriver \
      && ln -s /usr/bin/chromium /usr/local/bin/chrome-browser; \
    fi \
 && chrome-browser --version && chromedriver --version \
 && rm -rf /tmp/* /var/lib/apt/lists/*

ENV CHROME_BIN=/usr/local/bin/chrome-browser \
    CHROMEDRIVER=/usr/local/bin/chromedriver

WORKDIR /tests
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

CMD ["python", "-m", "pytest"]
