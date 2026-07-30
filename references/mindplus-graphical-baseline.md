+# Mind+ 图形化 C++ 基线

本页只适用于课堂默认 Mind+ V1.8.1 RC3.0、上传模式中的“掌控板”Arduino/C++。生成星核板程序前，先用本页核对 API；不得根据 Adafruit、U8g2、MicroPython 或其他开发板经验猜方法名。

## Mind+ 扩展准备

手动 Arduino/C++ 编辑器不会看到代码就自动下载库。先在上传模式添加“掌控板”，再从左下角“扩展”页面添加本项目需要的模块：

| 代码头文件 | 扩展搜索名 | 扩展 ID |
|---|---|---|
| `DFRobot_URM10.h` | Ultrasonic Sensor | `sen0001` |
| `DFRobot_DHT.h` | DHT11/22 Temperature and Humidity Sensor | `dhtTHSensor` |
| `DFRobot_Servo.h` | Micro Servo | `steer` |
| `DFRobot_SerialMp3.h` | Serial MP3 module | `serialMp3` |

OLED 与 WS2812 使用“掌控板”随附的 `MPython.h`。出现 `No such file or directory` 时先补加对应扩展；不要让学生到网上手工搬 Arduino 库。

## 证据优先级

1. Mind+ 图形化积木的 C++ 生成器。
2. 本机对应类的公开头文件。
3. 用掌控板 FQBN 编译的最小验证程序。
4. DFRobot 对应版本文档。

发现新模块或新积木时，先查生成器和头文件，再生成学生代码。找不到完全相同的 API 时停止猜测，给出待验证项。

## 串口 MP3 图形化映射

完整版已经按 Mind+ V1.8.1 RC3.0 图形化生成器、本机头文件和掌控板编译结果确认：

```cpp
#include <DFRobot_SerialMp3.h>
DFRobot_SerialMp3 serialMp3;

serialMp3.begin(&Serial1, P15, P16);
serialMp3.volume(30);   // 参数范围 0～100
serialMp3.playList(1); // 播放第 1 首
```

模块 TXD→P15、RXD→P16。播放、暂停、下一首和音量命令只在初始化、按钮事件或状态变化时发送，不能在每轮 `loop()` 重复发送。没有声音时先检查模块中是否已有第 1 首音频、扬声器、供电和 TX/RX，不要换成其他网上示例库。

本机来源：

- 图形化 C++ 生成器：`E:\Mind+\resources\app.asar\dist\lib.min.js`。
- 图形积木定义：`E:\Mind+\resources\app.asar\dist\chunks\dd8ced15635df11601d9.chunk.js`。
- `display` 类型：`E:\Mind+\Arduino\libraries\MPython\MPython_Display_I2C.h`。
- 显示公开 API：`E:\Mind+\Arduino\libraries\DFRobot_SSD1306\DFRobot_SSD1306.h`。
- DHT 生成器：`E:\Mind+\resources\app.asar\dist\chunks\70dee7bedc2191fa6bdf.chunk.js`。
- DHT 库：`E:\Mind+\Arduino\libraries\DFRobot_DHT\DFRobot_DHT.cpp`。

图形化 C++ 会自动包含 `MPython.h`，并用 `mPython.begin()` 初始化板载对象。手写星核板项目可只初始化实际需要的对象，例如外接 OLED 使用 `display.begin(0x3C)`，避免无故依赖其他板载器件。

## OLED 积木与 C++ 映射

| Mind+ 图形化积木 | 掌控板 C++ |
|---|---|
| 第 N 行显示文字 | `display.setCursorLine(N); display.printLine(text);` |
| 清除第 N 行 | `display.fillInLine(N, 0);` |
| 在坐标显示文字 | `display.setCursor(x, y); display.print(text);` |
| 屏幕全黑/清屏 | `display.fillScreen(0);` |
| 画像素 | `display.point(x, y, 1);` |
| 擦除像素 | `display.point(x, y, 0);` |
| 画线 | `display.line(x1, y1, x2, y2);` |
| 画矩形 | `display.rect(x, y, width, height, fill);` |
| 画空心圆 | `display.drawCircle(x, y, radius);` |
| 画实心圆 | `display.fillCircle(x, y, radius);` |
| 设置线宽 | `display.lineWidth(width);` |
| 旋转屏幕 | `display.setRotaion(...);`，库中确实拼作 `Rotaion` |

还可使用 `display.displayON()`、`display.displayOFF()`、`display.drawImage(...)`、`display.setBrushColor(...)` 和 `display.fillScreenRange(...)`。只有在本页或头文件已确认的方法才允许生成。

禁止生成 `display.drawPixel()`；正确方法是 `display.point()`。
禁止生成 `display.clear()`、`display.clearDisplay()` 或 `display.display()`；清屏使用 `display.fillScreen(0)`。
禁止生成 `display.drawLine()`、`display.drawRect()`、`display.fillRect()`；分别使用 `line()` 和 `rect(..., fill)`。

## 动态文字刷新

`display.print()` 只覆盖新字符串占用的像素。新内容比旧内容短时，右侧旧字符会残留。

整行数据优先使用图形化积木同款模式：

```cpp
display.setCursorLine(2);  // 行号 1～4
display.printLine(String("温度: ") + String(temperature, 1) + " C");
```

`printLine()` 会先清除整行，再写入新内容。不要在它后面再调用 `printLine("")`，否则会把刚写的整行清掉。单独清行时才使用：

```cpp
display.fillInLine(2, 0);
```

必须保留同行其他内容时，先用 `fillScreenRange(row0, x1, x2, 0)` 清固定区域，再 `setCursor()+print()`。其中 `row0` 使用 0～3；整行接口 `setCursorLine/fillInLine` 使用 1～4。动态值只在变化时刷新，或限制到每 50～100ms 一次。

像素动画使用旧点熄灭、新点点亮：

```cpp
display.point(oldX, oldY, 0);
display.point(newX, newY, 1);
```

移动复杂图形时，先用黑色实心矩形清旧包围盒，再画新图。不要因为 `drawPixel()` 不存在就退回字符画；图形化预设已经提供像素与基础图元 API。

## DHT11 图形化与星核板实测

图形化积木生成：

```cpp
#include <DFRobot_DHT.h>
DFRobot_DHT dht;

dht.begin(P0, DHT11);
dht.getTemperature();
dht.getHumidity();
```

Mind+ 菜单同时允许 P0 和 P14；P14/GPIO19 不是输入专用脚，也没有固定的软件禁用。但星核板课堂实测出现 P14 持续为 0、换 P0 正常，因此 IDMS-0008 的课堂默认接法改为 P0。不要写成“所有纯数字口都不能用”；P14 应标为待排查接口，完整项目还要检查 SPI MISO 冲突和物理接触。

IDMS-0008 使用 3.3V 供电。模块 SIG 有约 5.1kΩ 上拉；使用 5V 供电会把 SIG 上拉到不适合 ESP32 的电压。

当前 DFRobot DHT 库有两个重要行为：

- 首次通信超时或校验失败时保留初始值 0，不返回 `NAN`；所以 `isnan()` 不能识别失败。
- 每次 getter 都会重新发起总线读取；温度与湿度 getter 不能紧挨调用。

课堂模板在 `setup()` 后等待 2500ms，每 2500ms 只调用一个 getter，温度和湿度交替读取。湿度正常范围为约 5～95%RH，湿度为 0 可直接作为通信失败提示。温度 0°C 可能是真实值，需结合湿度、环境和连续读数判断。

## C++ 与 MicroPython 不得混用

Mind+ 的 MicroPython 屏幕 API 是 `oled.pixel()`、`oled.line()`、`oled.rect()`、`oled.fill_rect()`、`oled.show()` 等。它们不是 Arduino/C++ 的 `display.*` API。学生在 Mind+ 中选择掌控板 Arduino/C++ 时，只使用本页的 C++ 映射。
