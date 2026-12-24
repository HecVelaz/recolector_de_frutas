#pragma once
#include <cstdint>
enum pcnt_unit_t { PCNT_UNIT_0, PCNT_UNIT_1, PCNT_UNIT_2, PCNT_UNIT_3 };
extern int64_t gCuentas;
class EncoderPCNT { public: template <class... A> bool begin(A...) { return true; } int64_t count() const { return gCuentas; } };
