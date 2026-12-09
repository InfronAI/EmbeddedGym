FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev make valgrind \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY Makefile gym.h vm.c firmware.c smoke.c ./
COPY bench/benchmark.py bench/workload.py bench/runner.c gym.h /opt/fir-bench/
COPY vm.c firmware.c /opt/fir-bench/baseline/
COPY --chmod=755 bench/fir-bench /usr/local/bin/fir-bench
RUN useradd --create-home --uid 10001 agent && chown -R agent:agent /app
