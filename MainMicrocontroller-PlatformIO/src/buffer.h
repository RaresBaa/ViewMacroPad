#ifndef BUFFER_H
#define BUFFER_H

template<typename T>
class CircularBuffer {
private:
    T* buffer;
    int size;
    int capacity;
    int head;
public:
    CircularBuffer(int size) : buffer(new T[size]), size(0), capacity(size), head(0) {
        // Initialize the buffer with default values
        for (int i = 0; i < capacity; ++i) {
            buffer[i] = T(); // Default constructor for type T
        }
    }

    ~CircularBuffer() {
        delete[] buffer;
    }

    void push(const T& element) {
        //Override the oldest element
        buffer[head] = element;
        //Move head to the next position
        head = (head + 1) % capacity;
        if (size < capacity) {
            size++;
        }
    }

    T& operator[](int index) {
        //for the index take into account the head
        int realIndex = (head + index) % capacity;
        return buffer[realIndex];
    }

    int getSize() const {
        return size;
    }
};

#endif