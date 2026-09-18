---
name: protocol-hardware-protocol
description: Rules for projects with embedded or IoT components — integration contracts between firmware and backend, PlatformIO build verification, mocks that unblock software QA, and honesty about what cannot be verified without physical hardware. Use in any milestone with firmware in scope.
user-invocable: false
---

# SPARK Hardware Protocol

Hardware introduces a failure mode software does not have: **the agent cannot see
the thing**. It cannot watch an LED, measure a voltage, or confirm a board
actually booted. Every rule here exists to keep that limitation visible rather
than letting it become a false claim.

## The integration contract comes first

Before firmware or backend is written, `architect` defines the contract: exact
payload shape, transport, auth, retry and timeout behaviour, and every error
case.

Firmware and backend are built by different agents, often in different sessions.
Without one written contract they will diverge in small ways that are expensive
to find, because each half looks correct in isolation.

If the contract turns out to be wrong, change the contract and tell both sides.
Never diverge from it locally.

## Build verification is the floor

`pio run` must succeed. Firmware that compiles only in principle is not a change.
Report the actual build output, including flash and RAM usage, so the operator
sees headroom shrinking before it runs out.

## Mocks unblock everything else

For every device-to-backend interaction, produce a script that fires realistic
payloads at the real API. Software QA then proceeds without the physical device
present.

This is what stops one unplugged board from blocking an entire milestone, and it
is worth building even when hardware is available.

## State assumptions explicitly

Clock speed, available RAM, power budget, duty cycle, network conditions, sensor
tolerances. Write them down so the human can correct a wrong assumption before a
board is flashed rather than after.

## Failure modes are the specification

For every device: what happens when Wi-Fi drops mid-send, the server returns 500,
the buffer fills, the clock drifts, power browns out, or the device reboots
mid-operation. A device in a barn will experience all of these. Specify and
implement the behaviour rather than discovering it in the field.

## Honesty about verification

Anything requiring physical hardware is marked **manual-only**, with the exact
steps for the human to perform and the expected result.

Never write that something works on-device. You do not know that. Write what you
built, what you verified, and what remains for the human to confirm.
