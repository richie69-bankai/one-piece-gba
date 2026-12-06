TARGET      := one_piece_gba
BUILD       := build
LIBBUTANO   := butano_engine/butano
PYTHON      := python3
SOURCES     := src
INCLUDES    := include
DATA        :=
GRAPHICS    := graphics
AUDIO       := audio
DMGAUDIO    := dmg_audio
ROMTITLE    := ONE PIECE
ROMCODE     := OPGB
USERFLAGS   :=
USERCXXFLAGS:=
USERASFLAGS :=
USERLDFLAGS :=
USERLIBDIRS :=
USERLIBS    :=
DEFAULTLIBS :=
STACKTRACE  :=
USERBUILD   :=
EXTTOOL     :=

ifndef LIBBUTANOABS
export LIBBUTANOABS := $(realpath $(LIBBUTANO))
endif

include $(LIBBUTANOABS)/butano.mak
