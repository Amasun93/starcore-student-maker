# Mind+ Arduino 已验证代码模式

以下模式以“物理主控为星核板、Mind+ 中选择掌控板”为前提。完整项目应合并成一个 `.ino`，不要让学生拼接零散片段。

## 统一规则

- 掌控板目标默认先包含 `MPython.h`。它已经带入 `display`、`DFRobot_NeoPixel`、SSD1306、Wire 和掌控板字体相关依赖。
- 使用 OLED 或 WS2812 时不要再写 `#include <DFRobot_SSD1306_I2C.h>`、`#include <DFRobot_NeoPixel.h>`；需要 DHT11、舵机等未由 `MPython.h` 带入的库时，才单独包含对应头文件。
- 禁止在课堂默认 Mind+ V1.8.1 RC3.0 的掌控板上传模式中生成 U8g2。当前构建链会出现 `u8g2_DrawGlyph` 等 `undefined reference` 链接错误。
- 只使用本机 Mind+ 头文件中存在的 API。DFRobot NeoPixel 支持 `setPixelColor()`、`setRangeColor()`、`Color()` 和 `rgbToColor()`；不支持 Adafruit 风格的 `ColorHSV()`。
- 代码中使用 `P8`、`P_H`、`P_O` 等掌控板别名，接线说明同时写出星核板丝印。
- DHT11 每 2500 ms 只调用一个 getter；超声波每 80～120 ms 测距一次。
- 多模块项目用 `millis()` 分节拍。只有超声波触发脉冲允许微秒级等待。
- 传感器无效时，灯带转为黄色或熄灭，舵机保持安全角度，不继续危险动作。

### 官方资料与本机基线

- DFRobot 掌控板官方页 `https://wiki.dfrobot.com.cn/_SKU_DFR0608_掌控板` 确认：主控为 ESP32、工作电压 3.3V、OLED 为 1.3 英寸 128×64 且支持中英文；P19 是 I²C SCL，P20 是 I²C SDA，并与板上 OLED/传感器共享总线。
- DFRobot 通用 Gravity OLED 页面 `https://wiki.dfrobot.com.cn/_SKU_DFR0486_Gravity_I2C_OLED-2864显示屏` 会建议 ESP32 使用 U8g2，但该页针对另一款 0.96 英寸通用 OLED 和常规 Arduino IDE 路线，不是本课堂的 IDMD-0021 + Mind+ 掌控板打包链路。
- 本机课堂默认 Mind+ V1.8.1 RC3.0 的库源码、生成代码和真实编译结果优先作为课堂执行基线。若通用 Wiki 与本机打包版本不一致，不把通用 U8g2 示例直接复制到学生代码；记录差异并按本文件的 `MPython.h` 模板生成。
- 资料优先级：星核板/自研模块原理图与实物接线 → 本机 Mind+ V1.8.1 RC3.0 库和手动编译结果 → 对应型号官方 Wiki → 其他型号或其他平台的通用示例。

## OLED 1.3 寸（IDMD-0021）

```cpp
#include <MPython.h>

void setup() {
  // 软件使用掌控板 display 逻辑；实物仍是星核板外接 OLED。
  display.begin(0x3C);  // OLED 整体插到信号板 6 个 I2C 接口中的任意空闲一个
  display.setCursorLine(1);
  display.printLine("StarCore ready");
  display.setCursorLine(2);
  display.printLine("你好");
  display.fillInLine(3, 0);
}

void loop() {}
```

外接屏是 SSD1306 兼容的 128×64 I²C 屏，且该模块已确认支持 3.3V/5V 供电。把四针线整体插入信号板 6 个 I²C 接口中的任意空闲一个；不要让学生逐根寻找 P19/P20。软件中的全局 `display` 对象会使用接口背后的默认板内总线 P20/P19，所以不需要再创建 SSD1306 对象。若黑屏，先检查插头是否对齐，再扫描 0x3C/0x3D；不要凭猜测更换库。

动态数值不要反复 `setCursor()+print()`，否则短内容覆盖长内容会留下旧字符。整行刷新使用 `setCursorLine(1..4)+printLine(完整内容)`；`printLine()` 会先清行。像素、清屏和图形 API 以 [mindplus-graphical-baseline.md](mindplus-graphical-baseline.md) 为准。

### 中文字库规则

掌控板编译目标定义了 `ARDUINO_ESP32_DEV`。在本机 Mind+ 的 `DFRobot_SSD1306.cpp` 中，这条分支的 `print("中文")` 从 Flash 地址 `0x400000` 读取 `Noto_Sans_CJK_SC_Light16.xbf`。因此：

- 不要为掌控板目标生成 `chCode` 数组，也不要声称 `setChCode()` 会让代码内点阵生效；该目标的实际中文路径会忽略 `setChCode()` 数据。
- 通过 Mind+ 桌面软件上传时，Mind+ 会检查并在需要时把 `Noto_Sans_CJK_SC_Light16.xbf` 写入 `0x400000`。第一次写入会比普通上传更久。
- 若代码显示英文正常、中文为空白或乱码，先用 Mind+ 图形化模式做一次只显示“你好”的上传，让 Mind+ 补齐字库；再回到 Arduino 代码模式上传。
- 只完成“编译/上传”不能证明中文显示正确。验收时必须亲眼看到外接 OLED 出现目标中文。
- 使用 Arduino CLI 或本地桥接器只上传应用程序时，可能不会写入 `0x400000` 字库；未检查字库前只能标记为“编译通过”，不能标记为“中文显示已通过”。

## DHT11（IDMS-0008）

```cpp
#include <MPython.h>
#include <DFRobot_DHT.h>

const int DHT_PIN = P0;
DFRobot_DHT dht;
bool readHumidityNext = true;

void setup() {
  Serial.begin(115200);
  dht.begin(DHT_PIN, DHT11);
  delay(2500);
}

void loop() {
  // 当前 Mind+ DHT 库每个 getter 都会触发一次总线读取，不能连续调用两个。
  if (readHumidityNext) {
    float humidity = dht.getHumidity();
    if (humidity >= 5.0f && humidity <= 95.0f) Serial.printf("H=%.1f%%\n", humidity);
    else Serial.printf("H invalid/raw=%.1f\n", humidity);
  } else {
    float temperature = dht.getTemperature();
    if (temperature >= -20.0f && temperature <= 60.0f) Serial.printf("T=%.1fC\n", temperature);
    else Serial.printf("T invalid/raw=%.1f\n", temperature);
  }
  readHumidityNext = !readHumidityNext;
  delay(2500);
}
```

星核板课堂默认把 SIG 接 P0，并用 3.3V 供电。在多模块项目中每 2500 ms 只调用一个 getter，温度和湿度交替更新；不要在同一节拍连续调用两个 getter。当前库通信失败会保留初始值 0 而不是 `NAN`，因此湿度 0 应显示为通信失败，不使用 `isnan()`。

## 超声波（IDMS-0009）

```cpp
#include <MPython.h>
#include <DFRobot_URM10.h>

DFRobot_URM10 ultrasonic;

void setup() {
  Serial.begin(115200);
}

void loop() {
  float distanceCm = ultrasonic.getDistanceCM(P_H, P_O);
  if (distanceCm > 0.0f) Serial.printf("distance=%.1f cm\n", distanceCm);
  else Serial.println("ultrasonic timeout or wiring error");
  delay(100);
}
```

标准接线为 TRIG→H、ECHO→O；图形化扩展和历史工程都使用 `DFRobot_URM10`，不要改回手写 `pulseIn()`。当前库超时返回 0。模块若以 5V 供电，ECHO 必须先确认不超过 3.3V；必要时加分压或电平转换。

## 串口 MP3（IDMD-0002）

```cpp
#include <MPython.h>
#include <DFRobot_SerialMp3.h>

DFRobot_SerialMp3 serialMp3;

void setup() {
  // 模块 TXD 接 P15（主控 RX），模块 RXD 接 P16（主控 TX）。
  serialMp3.begin(&Serial1, P15, P16);
  serialMp3.volume(30);  // Mind+ 参数范围 0～100
  serialMp3.playList(1);
}

void loop() {}
```

先在 Mind+ 扩展页面添加 `Serial MP3 module`。`playList()` 的课堂曲目编号使用 1～255。播放、暂停、下一首和音量命令只在状态变化或按钮事件中发送，不要在每轮 `loop()` 重复发送。代码没有报错但无声音时，先确认模块存储中存在第 1 首可播放音频、扬声器连接和 5V 供电。该模式已在完整版中使用 Mind+ V1.8.1 RC3.0 随附库和掌控板目标编译通过。

## 三线 WS2812 灯带

```cpp
#include <MPython.h>

const int LED_PIN = P8;
const int LED_COUNT = 8;
DFRobot_NeoPixel strip;

void setStrip(uint8_t r, uint8_t g, uint8_t b) {
  for (int i = 0; i < LED_COUNT; ++i) strip.setPixelColor(i, r, g, b);
  strip.show();
}

void setup() {
  strip.begin(LED_PIN, LED_COUNT, 40, NEO_GRB + NEO_KHZ800);
  strip.clear();
  strip.show();
}

void loop() {
  setStrip(0, 40, 0);
}
```

`LED_COUNT` 必须改成实际灯珠数。灯带使用独立 5V、电源共地，可靠方案在 DIN 前加入 3.3V→5V 逻辑电平转换。

课堂推荐用 74AHCT125：VCC 接外部 5V、GND 接共地、`/OE` 接 GND、A 接 P8、Y 经 330Ω 电阻接灯带 DIN；芯片旁加 0.1µF 去耦，灯带电源入口加 500～1000µF 电容。按最坏约 60mA/灯珠估算电源并留至少 30% 余量。USB 给星核板供电时，不要把外部 5V 随意并入星核板 5V 轨。

## OLED 中文 + WS2812 合并基线

下面是课堂组合项目的标准写法。只包含 `MPython.h`，OLED 使用全局 `display`，外接灯带另建 `strip` 对象；不要再叠加 SSD1306、NeoPixel 或 U8g2 头文件。

```cpp
#include <MPython.h>

const int LED_PIN = P8;
const int LED_COUNT = 24;
const int BRIGHTNESS = 40;
const unsigned long STEP_MS = 30;

DFRobot_NeoPixel strip;
unsigned long lastStepMs = 0;
uint16_t colorStep = 0;

uint32_t wheel(uint8_t position) {
  position = 255 - position;
  if (position < 85) return strip.Color(255 - position * 3, 0, position * 3);
  if (position < 170) {
    position -= 85;
    return strip.Color(0, position * 3, 255 - position * 3);
  }
  position -= 170;
  return strip.Color(position * 3, 255 - position * 3, 0);
}

void setup() {
  Serial.begin(115200);

  display.begin(0x3C);
  display.setCursorLine(2);
  display.printLine("你好");

  strip.begin(LED_PIN, LED_COUNT, BRIGHTNESS, NEO_GRB + NEO_KHZ800);
  strip.clear();
  strip.show();
}

void loop() {
  unsigned long now = millis();
  if (now - lastStepMs < STEP_MS) return;
  lastStepMs = now;

  for (int i = 0; i < LED_COUNT; ++i) {
    uint8_t position = (i * 256 / LED_COUNT + colorStep) & 255;
    strip.setPixelColor(i, wheel(position));
  }
  strip.show();
  colorStep = (colorStep + 1) & 255;
}
```

### 链接错误恢复

若日志出现 `multiple definition of DFRobot_SSD1306...` 或 `undefined reference to u8g2_...`，先检查代码是否同时包含了 `MPython.h`、SSD1306、NeoPixel 或 U8g2。改成上面的单头文件模板后重新编译。

若代码已改但日志仍然指向已经删除的 U8g2 变量或旧行号，说明 Mind+ 仍在使用旧对象文件：

1. 保存代码并关闭 Mind+。
2. 在资源管理器地址栏输入 `%LOCALAPPDATA%\DFScratch`。
3. 只删除其中的 `cache` 文件夹；不要删除 `E:\Mind+\Arduino\libraries`，也不要删除学生项目。
4. 重新打开 Mind+，选择“掌控板”，再编译一次。

清缓存是“日志仍引用旧代码”时的恢复步骤，不是每次编译前都做的固定动作。

## 自研共阳 RGB 灯（IDMD-0001）

共阳模块低电平点亮，和三线 WS2812 不是同一种接法。

```cpp
#include <MPython.h>

const int RGB_PINS[3] = {P13, P14, P15};
const int RGB_CHANNELS[3] = {0, 1, 2};

void setRgb(uint8_t red, uint8_t green, uint8_t blue) {
  uint8_t values[3] = {red, green, blue};
  for (int i = 0; i < 3; ++i) ledcWrite(RGB_CHANNELS[i], 255 - values[i]);
}

void setup() {
  for (int i = 0; i < 3; ++i) {
    ledcSetup(RGB_CHANNELS[i], 5000, 8);
    ledcAttachPin(RGB_PINS[i], RGB_CHANNELS[i]);
  }
  setRgb(0, 0, 0);
}

void loop() { setRgb(0, 80, 0); }
```

## 普通三线 PWM 舵机

```cpp
#include <MPython.h>
#include <DFRobot_Servo.h>

const int SERVO_PIN = P9;
Servo doorServo;

void setup() {
  doorServo.attach(SERVO_PIN);
  doorServo.angle(90);
}

void loop() {}
```

舵机使用独立 5V 并与星核板共地。项目参数应提供 `SAFE_ANGLE`、`OPEN_ANGLE`、`CLOSED_ANGLE`，首次只在小范围测试。

## IDMM-0007 串口舵机驱动

资料未给出所有舵机通用的固定协议。未确认品牌、型号、波特率和帧格式时，只允许使用下面的只读诊断，不发送运动字节。

```cpp
#include <MPython.h>

HardwareSerial ServoBus(1);
const int SERVO_BUS_RX = P26;  // 接模块 TXD
const int SERVO_BUS_TX = P23;  // 接模块 RXD

void setup() {
  Serial.begin(115200);
  ServoBus.begin(9600, SERIAL_8N1, SERVO_BUS_RX, SERVO_BUS_TX);
  Serial.println("UART monitor only; no motion command sent");
}

void loop() {
  while (ServoBus.available()) Serial.printf("%02X ", ServoBus.read());
}
```

只有老师提供对应舵机协议后，才能添加命令帧，并先做校验和、ID、角度范围和急停检查。

## 多模块节拍骨架

```cpp
unsigned long lastDistanceMs = 0;
unsigned long lastDhtMs = 0;
unsigned long lastDisplayMs = 0;

void loop() {
  unsigned long now = millis();
  if (now - lastDistanceMs >= 100) {
    lastDistanceMs = now;
    // 读取超声波并更新状态
  }
  if (now - lastDhtMs >= 2500) {
    lastDhtMs = now;
    // 读取 DHT11
  }
  if (now - lastDisplayMs >= 500) {
    lastDisplayMs = now;
    // 刷新 OLED
  }
}
```

不要在每轮 `loop()` 反复写相同舵机角度或重刷相同灯带颜色；先比较状态是否变化。

接近检测控制运动部件时必须加入迟滞和连续样本确认，例如 20 cm 触发、25 cm 解除，各连续 3 次后切换。不要生成“手靠近就自动夹紧/关门”的逻辑；改为停止、打开、报警或抬起轻质指示物。需要自动关门时必须由老师确认反夹、限位、缓慢运动和急停方案。
