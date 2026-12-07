# FLM-V2-PROS-EZ-002, migrated using PROS conductor.
# Exact external EZ release; vendor code is unchanged.
EZ_TEMPLATE_VERSION := 4.0.0-beta.6

ROOT=.
CEXTS:=c
ASMEXTS:=s S
CXXEXTS:=cpp c++ cc
.DEFAULT_GOAL=quick
FWDIR:=$(ROOT)/firmware
BINDIR=$(ROOT)/bin
SRCDIR=$(ROOT)/src
INCDIR=$(ROOT)/include

WARNFLAGS+=
EXTRA_CFLAGS=
EXTRA_CXXFLAGS=

USE_PACKAGE:=1
IS_LIBRARY:=0
LIBNAME:=libpros
VERSION:=1.0.0

EXCLUDE_SRC_FROM_LIB+=$(SRCDIR)/main.cpp
#EXCLUDE_SRC_FROM_LIB+=$(foreach file, $(wildcard $(SRCDIR)/*.cpp), $(INCDIR)/**/*.hpp)

-include ./common.mk
