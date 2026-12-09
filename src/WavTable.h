// WavTable.h - reads a .wav file as a wavetable (Warpline 1.4: your own tables in <drive>/Warpline/Wavetables).
//
// Serum-style wavetables are WAV files of back-to-back single cycles, 2048 samples each, often with a "clm " chunk
// ("<!>2048 ...") that names the cycle length. Without one: a file that divides into 2048-sample cycles is read as
// those, a short file (up to 4096 samples) as one cycle, and anything else (1.5: a sample from the SD card browser)
// cut into 2048-sample frames from the start, up to 256 of them. PCM 8/16/24/32-bit and 32-bit float, any channel count
// (the first channel is used). Part of Warpline. GPLv3 (see LICENSE).

#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <string>
#include <vector>

namespace wavtable {

  struct Table {
    std::vector<float> samples;   // frames * frame_size, normalised to a peak of 1
    int frame_size = 0;
    int frames() const { return frame_size > 0 ? static_cast<int>(samples.size()) / frame_size : 0; }
  };

  constexpr int kMaxFrames = 256;
  constexpr size_t kMaxFileBytes = 16u * 1024u * 1024u;

  inline uint32_t le32(const unsigned char* p) { return p[0] | (p[1] << 8) | (p[2] << 16) | (static_cast<uint32_t>(p[3]) << 24); }
  inline uint16_t le16(const unsigned char* p) { return static_cast<uint16_t>(p[0] | (p[1] << 8)); }

  // Parses WAV bytes. Returns false (and an empty table) if they are not a usable wavetable.
  // ---- 1.5: samples (a WAV that is not laid out as a wavetable) ---------------------------------------------
  constexpr int kFrameOut = 2048;
  constexpr size_t kLoopFade = 256;

  // Takes out the frame's DC offset (so the cycle centres on zero).
  inline void removeDc(float* o, int n) {
    double mean = 0.0;
    for (int i = 0; i < n; ++i) mean += o[i];
    float dc = static_cast<float>(mean / n);
    for (int i = 0; i < n; ++i) o[i] -= dc;
  }

  // Unpitched sounds: 2048-sample slices. A slice doesn't loop (its end doesn't meet its start, and that jump, played
  // every cycle, is a harsh buzz), so its last kLoopFade samples cross-fade into the audio just before its start, which
  // runs straight into the start. The slices begin kLoopFade in, so the first has that audio too.
  inline size_t slicedFrames(const std::vector<float>& src, std::vector<float>& out) {
    if (src.size() < kLoopFade + kFrameOut)
      return 0;
    size_t frames = std::min<size_t>((src.size() - kLoopFade) / kFrameOut, kMaxFrames);
    out.assign(frames * kFrameOut, 0.0f);
    for (size_t k = 0; k < frames; ++k) {
      size_t start = kLoopFade + k * kFrameOut;
      float* o = out.data() + k * kFrameOut;
      for (size_t i = 0; i < static_cast<size_t>(kFrameOut); ++i) {
        float v = src[start + i];
        if (i >= kFrameOut - kLoopFade) {
          size_t j = i - (kFrameOut - kLoopFade);
          float a = (j + 0.5f) / kLoopFade;
          a = a * a * (3.0f - 2.0f * a);   // smoothstep
          v = (1.0f - a) * v + a * src[start - kLoopFade + j];
        }
        o[i] = v;
      }
      removeDc(o, kFrameOut);
    }
    return frames;
  }

  // The period (in samples, at 44.1 kHz or whatever the file is) around pos, by YIN on a 4x decimated copy, refined at
  // full rate; 0 when there is no clear pitch there. Periods 40 Hz-1 kHz at 44.1 kHz.
  inline int periodAt(const std::vector<float>& dec, const std::vector<float>& src, size_t pos) {
    constexpr int kDec = 4, kWin = 512, kMinLag = 11, kMaxLag = 276;   // decimated: 1 kHz .. 40 Hz
    size_t d0 = pos / kDec;
    if (d0 + kWin + kMaxLag >= dec.size())
      return 0;
    float diff[kMaxLag + 1];
    diff[0] = 1.0f;
    double running = 0.0;
    int best = 0;
    for (int lag = 1; lag <= kMaxLag; ++lag) {
      double sum = 0.0;
      for (int i = 0; i < kWin; ++i) {
        float e = dec[d0 + i] - dec[d0 + i + lag];
        sum += e * e;
      }
      running += sum;
      diff[lag] = running > 0.0 ? static_cast<float>(sum * lag / running) : 1.0f;   // cumulative mean normalised
    }
    for (int lag = kMinLag; lag < kMaxLag; ++lag)
      if (diff[lag] < 0.15f) {   // the first clear dip, at its bottom
        while (lag + 1 < kMaxLag && diff[lag + 1] < diff[lag]) ++lag;
        best = lag;
        break;
      }
    if (best == 0)
      return 0;
    // refine at full rate around kDec * best
    int lo = best * kDec - kDec, hi = best * kDec + kDec, refined = best * kDec;
    double least = 1e30;
    if (pos + 2048 + hi >= src.size())
      return refined;
    for (int lag = lo; lag <= hi; ++lag) {
      double sum = 0.0;
      for (int i = 0; i < 2048; i += 2) {
        float e = src[pos + i] - src[pos + i + lag];
        sum += e * e;
      }
      if (sum < least) { least = sum; refined = lag; }
    }
    return refined;
  }

  // Pitched sounds (vocals, instruments, synths): one real cycle per frame, found with the pitch at that point and
  // stretched to 2048 samples, so the sound keeps its character (as Vital's import does). A frame every 2048 samples
  // of the file, up to 256. 0 when under half the frames have a clear pitch (then it is sliced instead).
  inline size_t pitchedFrames(const std::vector<float>& src, std::vector<float>& out) {
    constexpr int kDec = 4;
    if (src.size() < 4096)
      return 0;
    std::vector<float> dec(src.size() / kDec);
    for (size_t i = 0; i < dec.size(); ++i) {   // a simple low-pass and decimate
      float sum = 0.0f;
      for (int j = 0; j < kDec; ++j) sum += src[i * kDec + j];
      dec[i] = sum / kDec;
    }
    size_t positions = std::min<size_t>(src.size() / kFrameOut, kMaxFrames);
    std::vector<int> periods(positions, 0);
    size_t pitched = 0;
    for (size_t k = 0; k < positions; ++k) {
      periods[k] = periodAt(dec, src, k * kFrameOut);
      if (periods[k] > 0) ++pitched;
    }
    if (pitched * 2 < positions || pitched == 0)
      return 0;
    // frames without a clear pitch borrow the nearest one's period
    int last = 0;
    for (size_t k = 0; k < positions; ++k) { if (periods[k]) last = periods[k]; else periods[k] = last; }
    for (size_t k = positions; k-- > 0;) { if (periods[k]) last = periods[k]; else periods[k] = last; }
    out.assign(positions * kFrameOut, 0.0f);
    size_t frames = 0;
    for (size_t k = 0; k < positions; ++k) {
      int p = periods[k];
      size_t start = std::max<size_t>(k * kFrameOut, static_cast<size_t>(p) + 1);   // a cycle before it, for the fade
      // start on an upward zero crossing near the position (the cycle then begins and ends near zero)
      for (int i = 0; i < p && start + i + 1 < src.size(); ++i)
        if (src[start + i] <= 0.0f && src[start + i + 1] > 0.0f) { start += i; break; }
      if (start + 2 * p + 2 >= src.size())
        break;
      float* o = out.data() + frames * kFrameOut;
      // the cycle, with its last eighth cross-faded into the cycle before (it then wraps without a jump)
      int fade = std::max(4, p / 8);
      for (int i = 0; i < kFrameOut; ++i) {
        float x = static_cast<float>(i) * p / kFrameOut;
        size_t i0 = static_cast<size_t>(x);
        float t = x - i0;
        float v = src[start + i0] + t * (src[start + i0 + 1] - src[start + i0]);
        if (x >= p - fade) {
          float a = (x - (p - fade)) / fade;
          a = a * a * (3.0f - 2.0f * a);
          size_t b = start + i0 - p;   // one period earlier
          float before = src[b] + t * (src[b + 1] - src[b]);
          v = (1.0f - a) * v + a * before;
        }
        o[i] = v;
      }
      removeDc(o, kFrameOut);
      ++frames;
    }
    out.resize(frames * kFrameOut);
    return frames;
  }

  inline bool parse(const std::vector<unsigned char>& b, Table& out) {
    out = Table();
    if (b.size() < 12 || std::memcmp(b.data(), "RIFF", 4) != 0 || std::memcmp(b.data() + 8, "WAVE", 4) != 0)
      return false;
    int format = 0, channels = 0, bits = 0, clm = 0;
    const unsigned char* data = nullptr;
    size_t data_size = 0;
    size_t pos = 12;
    while (pos + 8 <= b.size()) {
      const unsigned char* c = b.data() + pos;
      size_t size = le32(c + 4);
      size_t body = pos + 8;
      size_t avail = std::min(size, b.size() - body);
      if (std::memcmp(c, "fmt ", 4) == 0 && avail >= 16) {
        format = le16(c + 8);
        channels = le16(c + 10);
        bits = le16(c + 22);
        if (format == 0xFFFE && avail >= 26)   // WAVE_FORMAT_EXTENSIBLE: the sub-format's first two bytes
          format = le16(c + 8 + 24);
      }
      else if (std::memcmp(c, "clm ", 4) == 0 && avail >= 4) {
        std::string s(reinterpret_cast<const char*>(c + 8), std::min<size_t>(avail, 32));
        size_t k = s.find("<!>");
        if (k != std::string::npos)
          clm = std::atoi(s.c_str() + k + 3);
      }
      else if (std::memcmp(c, "data", 4) == 0) {
        data = c + 8;
        data_size = avail;
      }
      pos = body + size + (size & 1);
    }
    if (!data || channels < 1 || (format != 1 && format != 3))
      return false;
    int bytes = bits / 8;
    if ((format == 1 && (bits != 8 && bits != 16 && bits != 24 && bits != 32)) || (format == 3 && bits != 32))
      return false;
    size_t count = data_size / (static_cast<size_t>(bytes) * channels);
    if (count < 2)
      return false;

    std::vector<float> mono(count);
    for (size_t i = 0; i < count; ++i) {
      const unsigned char* p = data + i * bytes * channels;
      float v = 0.0f;
      if (format == 3) { float f; std::memcpy(&f, p, 4); v = f; }
      else if (bits == 8) v = (p[0] - 128) / 128.0f;
      else if (bits == 16) v = static_cast<int16_t>(le16(p)) / 32768.0f;
      else if (bits == 24) v = static_cast<int32_t>((p[0] << 8) | (p[1] << 16) | (static_cast<uint32_t>(p[2]) << 24)) / 2147483648.0f;
      else v = static_cast<int32_t>(le32(p)) / 2147483648.0f;
      mono[i] = std::isfinite(v) ? v : 0.0f;
    }

    int frame = 0;
    bool sample = false;
    if (clm >= 16 && clm <= 65536 && count >= static_cast<size_t>(clm))
      frame = clm;
    else if (count % 2048 == 0)
      frame = 2048;
    else if (count <= 4096)
      frame = static_cast<int>(count);
    else {
      frame = 2048;   // 1.5: any other sound (a sample): cut into 2048-sample frames, as Serum imports it
      sample = true;
    }
    size_t frames = std::min<size_t>(count / frame, kMaxFrames);
    if (sample) {
      std::vector<float> out_frames;
      size_t n = pitchedFrames(mono, out_frames);   // a sound with a clear pitch: one real cycle per frame
      if (n == 0)
        n = slicedFrames(mono, out_frames);         // drums, noise: slices with a loop crossfade
      if (n == 0)
        return false;
      mono = std::move(out_frames);
      frames = n;
    }
    mono.resize(frames * frame);

    float peak = 0.0f;
    for (float v : mono) peak = std::max(peak, std::fabs(v));
    if (peak < 1e-6f)
      return false;
    for (float& v : mono) v /= peak;
    out.samples = std::move(mono);
    out.frame_size = frame;
    return true;
  }

  inline bool load(const std::string& path, Table& out) {
    std::ifstream in(path, std::ios::binary);
    if (!in)
      return false;
    in.seekg(0, std::ios::end);
    std::streamoff size = in.tellg();
    if (size <= 0 || static_cast<size_t>(size) > kMaxFileBytes)
      return false;
    in.seekg(0);
    std::vector<unsigned char> b(static_cast<size_t>(size));
    in.read(reinterpret_cast<char*>(b.data()), size);
    return in && parse(b, out);
  }

} // namespace wavtable
