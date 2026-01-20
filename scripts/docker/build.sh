#!/bin/bash
cd ../../
docker build -t document-service:latest --platform=linux/amd64 .
