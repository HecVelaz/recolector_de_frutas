#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <algorithm>
using std::max; using std::min;
extern uint32_t gMs; inline uint32_t millis() { return gMs; }
#define INPUT_PULLUP 2
#define HIGH 1
#define LOW 0
inline void pinMode(int, int) {}
inline int digitalRead(int) { return HIGH; }   // final de carrera suelto
template <class T, class A, class B> T constrain(T x, A a, B b) { return x < a ? (T)a : (x > b ? (T)b : x); }
