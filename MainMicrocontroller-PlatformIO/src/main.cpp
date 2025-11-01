#include <KeyboardController.h>
#include "soft_uart.h"
#include "draw.h"


void keyPressed();
void onKeyConnected();
void onKeyDisconnected();
bool keyboardConnected = false;
USBHost usb;
KeyboardController keyboard(usb);

//If this is defined then the status leds will 
//show which microcontroller is using the serial port
#define StatusLedsShowSerial 1

#define StatusLed1 22
#define StatusLed2 23
#define StatusLed3 24
#define StatusLed4 25

#define SerialDisplay2 Serial3
#define SerialDisplay3 Serial2
#define SerialIO Serial1

using namespace soft_uart;
using namespace soft_uart::arduino_due;
#define RX_PIN 20 // software serial port's reception pin
#define TX_PIN 21 // software serial port's transmision pin
#define SOFT_UART_BIT_RATE 115200 // 57600 38400 1200 19200 9600 115200 300
#define RX_BUF_LENGTH 256 // software serial port's reception buffer length
#define TX_BUF_LENGTH 256 // software serial port's transmision buffer length
serial_tc4_declaration(RX_BUF_LENGTH,TX_BUF_LENGTH);
auto& SerialDisplay1=serial_tc4; // serial_tc4_t& serial_obj=serial_tc4;

//The display on this microcontroller will hold temperature graphs
CircularBuffer<uint8_t> temperature1(150);
CircularBuffer<uint8_t> temperature2(150);
CircularBuffer<uint8_t> temperature3(150);
CircularBuffer<uint8_t> temperature4(150);
inline void TemperatureDisplay();

String serialBuffer = "";

void setup(){
  Serial.begin(115200);
  SerialIO.begin(9600);
  SerialDisplay2.begin(115200);
  SerialDisplay3.begin(115200);
  SerialDisplay1.begin(
    RX_PIN,TX_PIN,SOFT_UART_BIT_RATE,
    soft_uart::data_bit_codes::EIGHT_BITS,
    soft_uart::parity_codes::NO_PARITY,
    soft_uart::stop_bit_codes::ONE_STOP_BIT
  );

  pinMode(StatusLed1, OUTPUT);
  pinMode(StatusLed2, OUTPUT);
  pinMode(StatusLed3, OUTPUT);
  pinMode(StatusLed4, OUTPUT);

  display_init();
  display_draw_waiting_to_connect();
  while(!Serial.available()){
    delay(100);
  }
  display_clear();
  display_draw_panel_border(0, WHITE);
  display_draw_panel_border(1, YELLOW);
}

void loop(){
  usb.Task();
  //Check if we need to relay any data from the inputs microcontroller to the PC
  while(SerialIO.available()){
    Serial.write(SerialIO.read());
  }
  if(Serial.available()){
    //If the first character is '1' the we will relay the rest of the data to the first display
    //Same for '2' and '3'
    char c = Serial.read();
    if(c == '1'){
      digitalWrite(StatusLed1, HIGH);
      while(Serial.available()){
        //because for the first display we are using a software serial port we need to cast the data
        auto data = Serial.read();
        SerialDisplay1.write(static_cast<uint8_t>(data&0xff));
      }
      digitalWrite(StatusLed1, LOW);
    }else if(c == '2'){
      digitalWrite(StatusLed2, HIGH);
      while(Serial.available()){
        SerialDisplay2.write(Serial.read());
      }
      digitalWrite(StatusLed2, LOW);
    }else if(c == '3'){
      digitalWrite(StatusLed3, HIGH);
      while(Serial.available()){
        SerialDisplay3.write(Serial.read());
      }
      digitalWrite(StatusLed3, LOW);
    }else if(c == '4'){
      //this display is attached to the main microcontroller so we can write directly to it
      digitalWrite(StatusLed4, HIGH);
      TemperatureDisplay();
      digitalWrite(StatusLed4, LOW);
    }
  }
}

void keyPressed() {
  //This function is called when a key on the keyboard is pressed
  //We will transmit the pressed key to the computer
  Serial.print("K ");
  Serial.println(keyboard.getKey());
}

void onKeyConnected(){
  keyboardConnected = true;
}

void onKeyDisconnected(){
  keyboardConnected = false;
}

inline uint8_t validateTemp(uint8_t temp) {
  if(temp == NULL){
    return 0;
  }
  // Ensure temperature is within a valid range (0-100)
  if(temp > 100) {
    return 100;
  } else if(temp < 0) {
    return 0;
  }
  return temp;
}

inline void TemperatureDisplay(){
  uint8_t temp1 = Serial.parseInt();
  uint8_t temp2 = Serial.parseInt();
  uint8_t temp3 = Serial.parseInt();
  uint8_t temp4 = Serial.parseInt();

  temperature1.push(validateTemp(temp1));
  temperature2.push(validateTemp(temp2));
  temperature3.push(validateTemp(temp3));
  temperature4.push(validateTemp(temp4));

  display_clear_panel(0);
  display_draw_double_graph(0, temperature1, temperature2, RED, GREEN);
  display_clear_panel(1);
  display_draw_double_graph(1, temperature3, temperature4, BLUE, YELLOW);

  display_clear_panel_title(0);
  display_draw_panel_title(0, 0, "T1:", RED);
  display_draw_panel_title(0, 18, String(temp1), YELLOW);
  display_draw_panel_title(0, 36, "T2:", GREEN);
  display_draw_panel_title(0, 54, String(temp2), YELLOW);

  display_clear_panel_title(1);
  display_draw_panel_title(1, 0, "T3:", BLUE);
  display_draw_panel_title(1, 18, String(temp3), YELLOW);
  display_draw_panel_title(1, 36, "T4:", YELLOW);
  display_draw_panel_title(1, 54, String(temp4), YELLOW);
}