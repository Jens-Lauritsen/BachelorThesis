#!/bin/bash

EVENT_NAME=$1
EVENT_DATA=$2

if [ -z "$EVENT_NAME" ]; then
  EVENT_NAME="test_event"
fi

if [ -z "$EVENT_DATA" ]; then
  EVENT_DATA="Hello from Bash script"
fi

particle publish "$EVENT_NAME" "$EVENT_DATA"