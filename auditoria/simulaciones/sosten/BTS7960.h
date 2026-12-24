#pragma once
class BTS7960 { public: template <class... A> bool begin(A...) { return true; } void setDuty(float) {} void coast() {} template <class... A> void enable(A...) {} template <class... A> void brake(A...) {} void on() {} void off() {} };
