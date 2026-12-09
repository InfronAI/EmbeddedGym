CFLAGS := -std=c11 -O3 -Wall -Wextra -Werror

.PHONY: check clean
check: smoke
	./smoke

smoke: vm.c firmware.c smoke.c gym.h
	$(CC) $(CFLAGS) vm.c firmware.c smoke.c -o $@

clean:
	rm -f smoke
