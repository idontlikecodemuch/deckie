// deckie_mf.h: audio files decoded by Windows' own Media Foundation (AAC and Apple Lossless in .m4a), for
// DeckieDecode on Windows. On every other system the one function reports that it is not available.
#ifndef DECKIE_MF_H
#define DECKIE_MF_H

#include <stdint.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

/// What `deckie_mf_decode` gives back. `samples` is interleaved 32-bit float, `frames` sample frames of `channels`
/// values each, at `sample_rate`; free it with `deckie_mf_free`.
typedef struct {
    float *samples;
    uint64_t frames;
    uint32_t sample_rate;
    uint32_t channels;
    /// The time stamp Media Foundation gave the first block of samples, in units of 100 nanoseconds.
    int64_t first_timestamp;
    /// How many blocks were read.
    uint32_t blocks;
} deckie_mf_audio;

/// Decodes the audio file at `path` (UTF-16, NUL-terminated) to float samples at the file's own rate and channel
/// count. Returns 0 on success. Otherwise: 1 when Media Foundation is not on this machine (not Windows, or a
/// Windows edition without media features), 2 when the file could not be opened or decoded; `message` (if not NULL)
/// then holds a short ASCII reason.
int deckie_mf_decode(const uint16_t *path, deckie_mf_audio *out, char *message, size_t message_size);

void deckie_mf_free(deckie_mf_audio *audio);

// Encoding (D49, Dec 5, 2026): Booth's set recordings on Windows, AAC-LC through Windows' own AAC encoder (a Media
// Foundation transform), written by the caller as an ADTS stream (each raw frame the encoder gives, behind a 7-byte
// ADTS header made here), so the file plays in ordinary players and keeps every frame written if Desk stops.

/// Bytes the encoder made, ready to append to the file; free with `deckie_mf_bytes_free`.
typedef struct {
    uint8_t *bytes;
    size_t count;
    size_t capacity;
} deckie_mf_bytes;

typedef struct deckie_mf_aac deckie_mf_aac;

/// Opens Windows' AAC encoder for 16-bit PCM at `sample_rate` (44100 or 48000) and `channels` (1 or 2), giving
/// `bytes_per_second` (16000: 128 kbps). Returns 0 and the encoder in `out`; 1 when there is no encoder on this
/// machine (not Windows, a Windows without media features, no AAC encoder registered); 2 when it would not take this
/// format. `message` then holds a short ASCII reason.
int deckie_mf_aac_open(uint32_t sample_rate, uint32_t channels, uint32_t bytes_per_second, deckie_mf_aac **out,
                       char *message, size_t message_size);

/// Encodes `frames` frames of interleaved 16-bit samples; the ADTS frames ready so far are appended to `out`. The
/// encoder keeps a frame or two back until more sound (or `deckie_mf_aac_finish`) comes. Returns 0, or 2 with a reason.
int deckie_mf_aac_encode(deckie_mf_aac *encoder, const int16_t *pcm, uint32_t frames, deckie_mf_bytes *out,
                         char *message, size_t message_size);

/// The frames the encoder still holds, appended to `out`. Returns 0, or 2 with a reason.
int deckie_mf_aac_finish(deckie_mf_aac *encoder, deckie_mf_bytes *out, char *message, size_t message_size);

void deckie_mf_aac_close(deckie_mf_aac *encoder);

void deckie_mf_bytes_free(deckie_mf_bytes *bytes);

#ifdef __cplusplus
}
#endif

#endif
