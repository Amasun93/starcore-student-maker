#include <MPython.h>
#include <DFRobot_SerialMp3.h>

DFRobot_SerialMp3 serialMp3;

void setup() {
  // 模块 TXD 接 P15（主控 RX），模块 RXD 接 P16（主控 TX）。
  serialMp3.begin(&Serial1, P15, P16);
  serialMp3.volume(30);
  serialMp3.playList(1);
}

void loop() {}
