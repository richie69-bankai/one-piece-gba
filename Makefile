TARGET      :=  one-piece-gba
BUILD       :=  build
LIBBUTANO   :=  butano/butano
PYTHON      :=  python3
SOURCES     :=  src
INCLUDES    :=  butano/common/include
DATA        :=
GRAPHICS    :=  graphics butano/common/graphics
AUDIO       :=  audio
DMGAUDIO    :=
ROMTITLE    :=  ONEPIECEGBA
ROMCODE     :=  OPGB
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
