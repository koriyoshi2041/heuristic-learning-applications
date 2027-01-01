#pragma once
// Approximate exp2 on 0 < x <= 1. At zero return the limit.
// Compile without fast-math or implicit contraction. Optional tiny-input
// handling returns the rounded limit when the first division would overflow.
namespace short_exp2 {

inline double ref7(double x) {
  double y = 0x1.fffffff8cbc12p-1;
  if (x >= 0x1p-1000) {
    const double t = x + 0x1.6a006dd69a24cp+6 / x;
    const double s = t + 0x1.dad66e2fc4261p+7 / t;
    y += 0x1.f5d745664fd58p+5 / (-0x1.f5d72f6f3f757p+4 + s);
  }
  return y;
}
inline double ref8(double x) {
  double y = 0x1.fffffffff15f3p-1;
  if (x >= 0x1p-1000) {
    const double t = x + 0x1.6998f0a4fa36dp+8 / x;
    const double s = t + 0x1.d994d6706947cp+9 / t;
    y += 0x1.f547ccb58821dp+6 / (-0x1.f547cc03fe9ebp+5 + s);
  }
  y *= y;
  return y;
}
inline double ref9(double x) {
  double y = -0x1.ffffffffffe29p-1;
  if (x >= 0x1p-1000) {
    const double t = x + 0x1.697efe4bb7338p+10 / x;
    const double s = t + 0x1.d94400f8ce597p+11 / t;
    y += -0x1.f523d46ffa498p+7 / (-0x1.f523d46a6a02ap+6 + s);
  }
  y *= y;
  y *= y;
  return y;
}
inline double ref10(double x) {
  double y = 0x1.ffffffffffffcp-1;
  if (x >= 0x1p-1000) {
    const double t = x + 0x1.6978873513c61p+12 / x;
    const double s = t + 0x1.d92fd97349551p+13 / t;
    y += 0x1.f51addff505d7p+8 / (-0x1.f51addff21d18p+7 + s);
  }
  y *= y;
  y *= y;
  y *= y;
  return y;
}
inline double rounded7(double x) {
  double y = 0x1.fffffffb28999p-1;
  if (x >= 0x1p-1000) {
    const double t = x + 0x1.69f9c95093620p+6 / x;
    const double s = t + 0x1.dac1dd37bac49p+7 / t;
    y += 0x1.f5ce0fa9da09dp+5 / (-0x1.f5cdfd5cca229p+4 + s);
  }
  return y;
}
inline double rounded8(double x) {
  double y = 0x1.fffffffff62c7p-1;
  if (x >= 0x1p-1000) {
    const double t = x + 0x1.699747d4827dbp+8 / x;
    const double s = t + 0x1.d98fac360a177p+9 / t;
    y += 0x1.f5457fc9533c6p+6 / (-0x1.f5457f356bad2p+5 + s);
  }
  y *= y;
  return y;
}
inline double rounded9(double x) {
  double y = -0x1.ffffffffffec4p-1;
  if (x >= 0x1p-1000) {
    const double t = x + 0x1.697e942ea33d6p+10 / x;
    const double s = t + 0x1.d942b6410068bp+11 / t;
    y += -0x1.f523415529c2cp+7 / (-0x1.f523415087586p+6 + s);
  }
  y *= y;
  y *= y;
  return y;
}
inline double rounded10(double x) {
  double y = 0x1.ffffffffffffep-1;
  if (x >= 0x1p-1000) {
    const double t = x + 0x1.6978634c80d94p+12 / x;
    const double s = t + 0x1.d92f697fd372ep+13 / t;
    y += 0x1.f51aac37b337bp+8 / (-0x1.f51aac378f2a7p+7 + s);
  }
  y *= y;
  y *= y;
  y *= y;
  return y;
}
inline double balanced10(double x) {
  double y = 0x1.ffffffffffffdp-1;
  if (x >= 0x1p-1000) {
    const double t = x + 0x1.6978818067872p+12 / x;
    const double s = t + 0x1.d92fc7a9815b3p+13 / t;
    y += 0x1.f51ad616642b6p+8 / (-0x1.f51ad61637e4ap+7 + s);
  }
  y *= y;
  y *= y;
  y *= y;
  return y;
}
} // namespace short_exp2
