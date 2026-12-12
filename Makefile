#---------------------------------------------------------------------------------------------------------------------
​ONE PIECE GBA — Butano Engine Makefile
​#---------------------------------------------------------------------------------------------------------------------
TARGET      := one-piece-gba
BUILD       := build
LIBBUTANO   := butano/butano
PYTHON      := python3
SOURCES     := src
INCLUDES    := include
DATA        :=
GRAPHICS    := graphics
AUDIO       :=
DMGAUDIO    :=
ROMTITLE    := ONE PIECE
ROMCODE     := OPGB
USERFLAGS   := -O2
USERCXXFLAGS := -Wno-unused-variable -Wno-unused-function
USERASFLAGS :=
USERLDFLAGS :=
USERLIBDIRS :=
USERLIBS    :=
DEFAULTLIBS :=
STACKTRACE  := false
USERBUILD   :=
EXTTOOL     :=
​#---------------------------------------------------------------------------------------------------------------------
​Export absolute butano path and include master Butano rules
​#---------------------------------------------------------------------------------------------------------------------
ifndef LIBBUTANOABS
export LIBBUTANOABS := (realpath(LIBBUTANO))
endif
​include $(LIBBUTANOABS)/butano.mak
