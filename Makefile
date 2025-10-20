# Ed Callaghan
# Basic make
# October 2025

CFLAGS	:= -c -fPIC -g -Og
OBJ			:= Messages.o
LIB			:= libmu2e-tracker-messaging.so

all: shared

shared: $(OBJ)
	gcc -shared -o $(LIB) $<

%.o: %.c
	$(CC) $(CFLAGS) -o $@ $<

clean:
	-rm -f $(OBJ) $(LIB)

.PHONY: clean
