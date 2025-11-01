#include "draw.h"

/*
There are multiple tft screens, each with it's own microcontroller:
  1. Cpu screen: on the top panel it shows individual cpu core usage
                on the bottom panel it shows total cpu usage over time
    The information received will be: the number of cores and the core individual usage
  2. Memory, gpu: on the top panel it shows the ram usage over time
                  on the bottom panel it shows the gpu usage over time
    The information received will be: the ram usage and the gpu usage
  3. IO: on the top panel it shows the network usage over time
        on the bottom panel it shows the disk usage over time
    The information reveived will be: network download and upload speed, disk read and write speed
In order to program the microcontrollers more easily, we will use defines
*/
//#define CPU_SCREEN 1
#define MEMORY_GPU_SCREEN 1
//#define IO_SCREEN 1


//Individual screen global variables
#ifdef CPU_SCREEN
  //for the cpu screen , over serial we will receive cpu core numbers and their usage separated by a space
  CircularBuffer<uint8_t> average_cpu_usage(150);
  //We store 150 datapoints for the average cpu usage over time in a circular buffer
#endif
#ifdef MEMORY_GPU_SCREEN
  //for the memory gpu screen, over serial we will receive the ram usage and gpu usage
  CircularBuffer<uint8_t> ram_usage(150);
  CircularBuffer<uint8_t> gpu_usage(150);
#endif
#ifdef IO_SCREEN
  // for the io screen, over serial we will receive the network and disk write and read speed.
  CircularBuffer<uint8_t> disk_read_usage(150);
  CircularBuffer<uint8_t> disk_write_usage(150);
  CircularBuffer<uint8_t> network_download_usage(150);
  CircularBuffer<uint8_t> network_upload_usage(150);
#endif


void setup() {
  Serial.begin(115200);
  display_init();
  //Display the waiting message until we get serial data
  display_draw_waiting_to_connect();
  //wait for serial connection
  while(!Serial.available()) {
    delay(100);
  }
  //Clear the display
  display_clear();

  //Individual screen setup
  #ifdef CPU_SCREEN
    //Add panel border
    display_draw_panel_border(0, WHITE);
    display_draw_panel_border(1, WHITE);

  #endif
  #ifdef MEMORY_GPU_SCREEN
    //Add panel border
    display_draw_panel_border(0, MAGENTA);
    display_draw_panel_border(1, CYAN);

  #endif
  #ifdef IO_SCREEN
    //Add panel border
    display_draw_panel_border(0, YELLOW);
    display_draw_panel_border(1, GREEN);
  #endif

}

void loop() {
  //Individual screen loop
  #ifdef CPU_SCREEN
    if(Serial.available()){
      //First we read the number of cores and after that we read the usage of each core
      uint8_t cores_number = 0;
      cores_number = static_cast<uint8_t>(Serial.parseInt());
      uint8_t current_usage[cores_number];
      //As we read we also sum individual usage to get the average
      uint16_t average = 0;
      for(uint8_t i = 0; i < cores_number; i++){
        current_usage[i] = static_cast<uint8_t>(Serial.parseInt());
        average += current_usage[i];
      }
      average /= cores_number; // divide by the number of cores to get the average
      //make sure the average is not bigger than 100
      if(average > 100) {
        average = 100;
      }
      // We add the average to the circular buffer
      average_cpu_usage.push(average);
      // On the top panel we draw the average over time
      display_clear_panel(0);
      display_draw_graph(0, average_cpu_usage, RED);
      // We draw the title of the panel, including Total CPU usage
      display_clear_panel_title(0);
      display_draw_panel_title(0, 0, "Total CPU usage:", BLUE);
      display_draw_panel_title(0, 18, String(average), YELLOW);

      // On the bottom panel we draw the individual core usage
      display_clear_panel(1);
      display_draw_bar_chart(1, cores_number, current_usage, MAGENTA);
    }

  #endif
  #ifdef MEMORY_GPU_SCREEN
    if(Serial.available()){
      //First we read the ram usage and after that we read the gpu usage
      uint8_t ram = Serial.parseInt();
      uint8_t gpu = Serial.parseInt();
      // Make sure the ram and gpu usage are not bigger than 100
      if(ram > 100) {
        ram = 100;
      }
      if(gpu > 100) {
        gpu = 100;
      }
      // If the ram or gpu usage is less than 0, set it to 0
      if(ram < 15) {
        ram = 15;
      }
      if(gpu < 0) {
        gpu = 0;
      }
      // We add the ram and gpu usage to the circular buffer
      ram_usage.push(ram);
      gpu_usage.push(gpu);
      // On the top panel we draw the ram usage over time
      display_clear_panel(0);
      display_draw_graph(0, ram_usage, YELLOW);
      // On the bottom panel we draw the gpu usage over time
      display_clear_panel(1);
      display_draw_graph(1, gpu_usage, GREEN);
      // The titles of the panels will contain the usage of the ram and gpu
      display_clear_panel_title(0);
      display_clear_panel_title(1);
      display_draw_panel_title(0, 0, "RAM usage:", BLUE);
      display_draw_panel_title(0, 18, String(ram), YELLOW);
      display_draw_panel_title(1, 0, "GPU usage:", BLUE);
      display_draw_panel_title(1, 18, String(gpu), YELLOW);
    }

  #endif
  #ifdef IO_SCREEN
    if(Serial.available()){
      //First we read the io usages
      uint8_t network_download = Serial.parseInt();
      uint8_t network_upload = Serial.parseInt();
      uint8_t disk_read = Serial.parseInt();
      uint8_t disk_write = Serial.parseInt();
      // We add the io usages to the circular buffer
      network_download_usage.push(network_download);
      network_upload_usage.push(network_upload);
      disk_read_usage.push(disk_read);
      disk_write_usage.push(disk_write);
      // On the top panel we draw the network usage over time
      display_clear_panel(0);
      display_draw_double_graph(0, network_download_usage, network_upload_usage, RED, GREEN);
      // On the bottom panel we draw the disk usage over time
      display_clear_panel(1);
      display_draw_double_graph(1, disk_read_usage, disk_write_usage, MAGENTA, CYAN);
      // The titles of the panels will contain the usage of the network and disk
      display_clear_panel_title(0);
      display_clear_panel_title(1);
      display_clear_panel_title(0);
      display_clear_panel_title(1);
      display_draw_panel_title(0, 0, "Network usage:", BLUE);
      display_draw_panel_title(0, 18, "D: " + String(network_download) + " U: " + String(network_upload), YELLOW);
      display_draw_panel_title(1, 0, "Disk usage:", BLUE);
      display_draw_panel_title(1, 14, "R: " + String(disk_read) + " W: " + String(disk_write), YELLOW);
    }
  #endif

}