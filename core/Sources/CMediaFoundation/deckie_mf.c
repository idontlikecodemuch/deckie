// deckie_mf.c: Media Foundation's source reader, asked for float samples and read to the end; and Windows' AAC
// encoder, for Booth's set recordings (below).
//
// Nothing here is linked against Media Foundation: its three libraries are opened at run time (LoadLibraryW), because
// the Windows "N" editions come without the media features, and a program linked against mfplat.dll would not start
// there at all. With the libraries missing, the function says so and the caller reports the file as unreadable.
// The identifiers Media Foundation's headers declare (GUIDs) are defined here by including initguid.h first, so no
// import library is needed either.

#include "deckie_mf.h"

#if defined(_WIN32)

#define COBJMACROS
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <initguid.h>
#include <mfapi.h>
#include <mfidl.h>
#include <mfreadwrite.h>
#include <mferror.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>

typedef HRESULT (WINAPI *co_initialize_fn)(LPVOID, DWORD);
typedef HRESULT (WINAPI *mf_startup_fn)(ULONG, DWORD);
typedef HRESULT (WINAPI *mf_create_media_type_fn)(IMFMediaType **);
typedef HRESULT (WINAPI *mf_create_reader_fn)(LPCWSTR, IMFAttributes *, IMFSourceReader **);

static INIT_ONCE once = INIT_ONCE_STATIC_INIT;
static co_initialize_fn co_initialize;
static mf_create_media_type_fn mf_create_media_type;
static mf_create_reader_fn mf_create_reader;
static int available;

static BOOL CALLBACK load(PINIT_ONCE o, PVOID p, PVOID *c) {
    (void)o; (void)p; (void)c;
    HMODULE ole = LoadLibraryW(L"ole32.dll");
    HMODULE plat = LoadLibraryW(L"mfplat.dll");
    HMODULE rw = LoadLibraryW(L"mfreadwrite.dll");
    if (!ole || !plat || !rw) return TRUE;
    co_initialize = (co_initialize_fn)(void *)GetProcAddress(ole, "CoInitializeEx");
    mf_startup_fn startup = (mf_startup_fn)(void *)GetProcAddress(plat, "MFStartup");
    mf_create_media_type = (mf_create_media_type_fn)(void *)GetProcAddress(plat, "MFCreateMediaType");
    mf_create_reader = (mf_create_reader_fn)(void *)GetProcAddress(rw, "MFCreateSourceReaderFromURL");
    if (!co_initialize || !startup || !mf_create_media_type || !mf_create_reader) return TRUE;
    co_initialize(NULL, COINIT_MULTITHREADED);
    if (FAILED(startup(MF_VERSION, MFSTARTUP_LITE))) return TRUE;
    available = 1;
    return TRUE;
}

static int fail(char *message, size_t size, const char *what, HRESULT hr) {
    if (message && size) snprintf(message, size, "%s (Windows error 0x%08lX)", what, (unsigned long)hr);
    return 2;
}

int deckie_mf_decode(const uint16_t *path, deckie_mf_audio *out, char *message, size_t message_size) {
    memset(out, 0, sizeof(*out));
    InitOnceExecuteOnce(&once, load, NULL, NULL);
    if (!available) {
        if (message && message_size) snprintf(message, message_size, "Windows' media features are not on this PC");
        return 1;
    }
    // Each thread that uses Media Foundation joins COM; joining twice is harmless.
    co_initialize(NULL, COINIT_MULTITHREADED);

    IMFSourceReader *reader = NULL;
    IMFMediaType *want = NULL, *got = NULL;
    HRESULT hr = mf_create_reader((LPCWSTR)path, NULL, &reader);
    if (FAILED(hr)) return fail(message, message_size, "Windows could not open the file", hr);
    int result = 0;
    float *samples = NULL;
    size_t count = 0, capacity = 0;

    IMFSourceReader_SetStreamSelection(reader, (DWORD)MF_SOURCE_READER_ALL_STREAMS, FALSE);
    hr = IMFSourceReader_SetStreamSelection(reader, (DWORD)MF_SOURCE_READER_FIRST_AUDIO_STREAM, TRUE);
    if (FAILED(hr)) { result = fail(message, message_size, "the file has no audio Windows can read", hr); goto done; }
    hr = mf_create_media_type(&want);
    if (FAILED(hr)) { result = fail(message, message_size, "Windows could not set up the decoder", hr); goto done; }
    IMFMediaType_SetGUID(want, &MF_MT_MAJOR_TYPE, &MFMediaType_Audio);
    IMFMediaType_SetGUID(want, &MF_MT_SUBTYPE, &MFAudioFormat_Float);
    hr = IMFSourceReader_SetCurrentMediaType(reader, (DWORD)MF_SOURCE_READER_FIRST_AUDIO_STREAM, NULL, want);
    if (FAILED(hr)) { result = fail(message, message_size, "Windows has no decoder for this file", hr); goto done; }
    hr = IMFSourceReader_GetCurrentMediaType(reader, (DWORD)MF_SOURCE_READER_FIRST_AUDIO_STREAM, &got);
    if (FAILED(hr)) { result = fail(message, message_size, "Windows could not say what the decoder gives", hr); goto done; }
    UINT32 rate = 0, channels = 0, bits = 0;
    IMFMediaType_GetUINT32(got, &MF_MT_AUDIO_SAMPLES_PER_SECOND, &rate);
    IMFMediaType_GetUINT32(got, &MF_MT_AUDIO_NUM_CHANNELS, &channels);
    IMFMediaType_GetUINT32(got, &MF_MT_AUDIO_BITS_PER_SAMPLE, &bits);
    if (rate == 0 || channels == 0 || bits != 32) {
        result = fail(message, message_size, "the decoder did not give 32-bit float samples", E_FAIL);
        goto done;
    }

    for (;;) {
        DWORD flags = 0;
        LONGLONG stamp = 0;
        IMFSample *sample = NULL;
        hr = IMFSourceReader_ReadSample(reader, (DWORD)MF_SOURCE_READER_FIRST_AUDIO_STREAM, 0, NULL, &flags, &stamp, &sample);
        if (FAILED(hr)) { result = fail(message, message_size, "the file could not be decoded to its end", hr); break; }
        if (flags & MF_SOURCE_READERF_CURRENTMEDIATYPECHANGED) {
            if (sample) IMFSample_Release(sample);
            result = fail(message, message_size, "the file changes its format part way", E_FAIL);
            break;
        }
        if (sample) {
            IMFMediaBuffer *buffer = NULL;
            if (SUCCEEDED(IMFSample_ConvertToContiguousBuffer(sample, &buffer))) {
                BYTE *data = NULL;
                DWORD length = 0;
                if (SUCCEEDED(IMFMediaBuffer_Lock(buffer, &data, NULL, &length))) {
                    size_t n = length / sizeof(float);
                    if (count + n > capacity) {
                        size_t bigger = capacity ? capacity * 2 : (size_t)1 << 20;
                        while (bigger < count + n) bigger *= 2;
                        float *grown = (float *)realloc(samples, bigger * sizeof(float));
                        if (!grown) {
                            IMFMediaBuffer_Unlock(buffer);
                            IMFMediaBuffer_Release(buffer);
                            IMFSample_Release(sample);
                            result = fail(message, message_size, "not enough memory for the decoded audio", E_OUTOFMEMORY);
                            break;
                        }
                        samples = grown;
                        capacity = bigger;
                    }
                    memcpy(samples + count, data, n * sizeof(float));
                    count += n;
                    IMFMediaBuffer_Unlock(buffer);
                }
                IMFMediaBuffer_Release(buffer);
            }
            if (out->blocks == 0) out->first_timestamp = (int64_t)stamp;
            out->blocks += 1;
            IMFSample_Release(sample);
        }
        if (flags & MF_SOURCE_READERF_ENDOFSTREAM) break;
    }
    if (result == 0) {
        out->samples = samples;
        out->frames = (uint64_t)(count / channels);
        out->sample_rate = rate;
        out->channels = channels;
        samples = NULL;
    }

done:
    free(samples);
    if (got) IMFMediaType_Release(got);
    if (want) IMFMediaType_Release(want);
    if (reader) IMFSourceReader_Release(reader);
    return result;
}

void deckie_mf_free(deckie_mf_audio *audio) {
    free(audio->samples);
    audio->samples = NULL;
    audio->frames = 0;
}


// ---- Encoding: Windows' AAC encoder for Booth's set recordings (D49, Dec 5, 2026) ----------------------------------
//
// The encoder is found by Media Foundation's own list of transforms (MFTEnumEx: an audio encoder from PCM to AAC), so
// nothing names its class, and it is opened through the same libraries as the reader, at run time. It is given 16-bit
// PCM and asked for raw AAC-LC frames (payload type 0); each frame is written behind an ADTS header made here, so the
// file is a plain ADTS stream, as the Mac and the iPad write. IID_IMFTransform is spelled out below, since the headers
// only declare it (its definition is in an import library, which nothing here links).

typedef HRESULT (WINAPI *mft_enum_ex_fn)(GUID, UINT32, const MFT_REGISTER_TYPE_INFO *, const MFT_REGISTER_TYPE_INFO *,
                                         IMFActivate ***, UINT32 *);
typedef HRESULT (WINAPI *mf_create_sample_fn)(IMFSample **);
typedef HRESULT (WINAPI *mf_create_memory_buffer_fn)(DWORD, IMFMediaBuffer **);
typedef void (WINAPI *co_task_mem_free_fn)(LPVOID);

static INIT_ONCE encoder_once = INIT_ONCE_STATIC_INIT;
static mft_enum_ex_fn mft_enum_ex;
static mf_create_sample_fn mf_create_sample;
static mf_create_memory_buffer_fn mf_create_memory_buffer;
static co_task_mem_free_fn co_task_mem_free;
static int encoder_available;

static const IID deckie_iid_transform = { 0xbf94c121, 0x5b05, 0x4e6f, { 0x80, 0x00, 0xba, 0x59, 0x89, 0x61, 0x41, 0x4d } };

static BOOL CALLBACK load_encoder(PINIT_ONCE o, PVOID p, PVOID *c) {
    (void)o; (void)p; (void)c;
    InitOnceExecuteOnce(&once, load, NULL, NULL);
    if (!available) return TRUE;
    HMODULE ole = LoadLibraryW(L"ole32.dll");
    HMODULE plat = LoadLibraryW(L"mfplat.dll");
    if (!ole || !plat) return TRUE;
    mft_enum_ex = (mft_enum_ex_fn)(void *)GetProcAddress(plat, "MFTEnumEx");
    mf_create_sample = (mf_create_sample_fn)(void *)GetProcAddress(plat, "MFCreateSample");
    mf_create_memory_buffer = (mf_create_memory_buffer_fn)(void *)GetProcAddress(plat, "MFCreateMemoryBuffer");
    co_task_mem_free = (co_task_mem_free_fn)(void *)GetProcAddress(ole, "CoTaskMemFree");
    if (!mft_enum_ex || !mf_create_sample || !mf_create_memory_buffer || !co_task_mem_free) return TRUE;
    encoder_available = 1;
    return TRUE;
}

struct deckie_mf_aac {
    IMFTransform *transform;
    uint32_t rate;
    uint32_t channels;
    int frequency_index;
    DWORD output_size;
    int provides_samples;
    LONGLONG time;          // in units of 100 nanoseconds
};

static int say(char *message, size_t size, int code, const char *what, HRESULT hr) {
    if (message && size) snprintf(message, size, "%s (Windows error 0x%08lX)", what, (unsigned long)hr);
    return code;
}

static int frequency_index(uint32_t rate) {
    static const uint32_t rates[] = { 96000, 88200, 64000, 48000, 44100, 32000, 24000, 22050, 16000, 12000, 11025, 8000, 7350 };
    for (int i = 0; i < (int)(sizeof(rates) / sizeof(rates[0])); i++) if (rates[i] == rate) return i;
    return -1;
}

static int grow(deckie_mf_bytes *out, size_t more) {
    if (out->count + more <= out->capacity) return 1;
    size_t bigger = out->capacity ? out->capacity * 2 : 4096;
    while (bigger < out->count + more) bigger *= 2;
    uint8_t *b = (uint8_t *)realloc(out->bytes, bigger);
    if (!b) return 0;
    out->bytes = b;
    out->capacity = bigger;
    return 1;
}

// One raw AAC-LC frame behind its ADTS header: MPEG-4, no CRC, the LC profile, the rate's index, the channels, the
// frame's whole length (header included), the buffer fullness "variable" and one raw block.
static int append_frame(deckie_mf_aac *e, deckie_mf_bytes *out, const BYTE *frame, DWORD length) {
    size_t total = (size_t)length + 7;
    if (length == 0) return 1;
    if (total > 8191) return 0;
    if (!grow(out, total)) return 0;
    uint8_t *h = out->bytes + out->count;
    h[0] = 0xFF;
    h[1] = 0xF1;
    h[2] = (uint8_t)((1 << 6) | ((e->frequency_index & 0x0F) << 2) | ((e->channels >> 2) & 0x01));
    h[3] = (uint8_t)(((e->channels & 0x03) << 6) | ((total >> 11) & 0x03));
    h[4] = (uint8_t)((total >> 3) & 0xFF);
    h[5] = (uint8_t)(((total & 0x07) << 5) | 0x1F);
    h[6] = 0xFC;
    memcpy(h + 7, frame, length);
    out->count += total;
    return 1;
}

// Takes every frame the encoder has ready; 0 when it wants more sound, 2 on a failure.
static int take_output(deckie_mf_aac *e, deckie_mf_bytes *out, char *message, size_t size) {
    for (;;) {
        MFT_OUTPUT_DATA_BUFFER data;
        memset(&data, 0, sizeof(data));
        IMFSample *sample = NULL;
        IMFMediaBuffer *buffer = NULL;
        HRESULT hr;
        if (!e->provides_samples) {
            hr = mf_create_sample(&sample);
            if (FAILED(hr)) return say(message, size, 2, "Windows could not make room for the encoded sound", hr);
            hr = mf_create_memory_buffer(e->output_size ? e->output_size : 8192, &buffer);
            if (FAILED(hr)) { IMFSample_Release(sample); return say(message, size, 2, "Windows could not make room for the encoded sound", hr); }
            IMFSample_AddBuffer(sample, buffer);
            IMFMediaBuffer_Release(buffer);
            buffer = NULL;
            data.pSample = sample;
        }
        DWORD status = 0;
        hr = IMFTransform_ProcessOutput(e->transform, 0, 1, &data, &status);
        if (data.pEvents) IMFCollection_Release(data.pEvents);
        if (hr == MF_E_TRANSFORM_NEED_MORE_INPUT) {
            if (data.pSample) IMFSample_Release(data.pSample);
            return 0;
        }
        if (FAILED(hr)) {
            if (data.pSample) IMFSample_Release(data.pSample);
            return say(message, size, 2, "Windows' AAC encoder failed", hr);
        }
        int ok = 1;
        if (data.pSample && SUCCEEDED(IMFSample_ConvertToContiguousBuffer(data.pSample, &buffer))) {
            BYTE *bytes = NULL;
            DWORD length = 0;
            if (SUCCEEDED(IMFMediaBuffer_Lock(buffer, &bytes, NULL, &length))) {
                ok = append_frame(e, out, bytes, length);
                IMFMediaBuffer_Unlock(buffer);
            }
            IMFMediaBuffer_Release(buffer);
        }
        if (data.pSample) IMFSample_Release(data.pSample);
        if (!ok) return say(message, size, 2, "an encoded frame did not fit an ADTS frame", E_FAIL);
    }
}

int deckie_mf_aac_open(uint32_t sample_rate, uint32_t channels, uint32_t bytes_per_second, deckie_mf_aac **out,
                       char *message, size_t message_size) {
    *out = NULL;
    InitOnceExecuteOnce(&encoder_once, load_encoder, NULL, NULL);
    if (!encoder_available) {
        if (message && message_size) snprintf(message, message_size, "Windows' media features are not on this PC");
        return 1;
    }
    co_initialize(NULL, COINIT_MULTITHREADED);
    int index = frequency_index(sample_rate);
    if (index < 0 || channels < 1 || channels > 2) {
        if (message && message_size) snprintf(message, message_size, "AAC is not made here at %u Hz with %u channels",
                                              (unsigned)sample_rate, (unsigned)channels);
        return 2;
    }

    // The encoder, from Media Foundation's list: from PCM to AAC.
    MFT_REGISTER_TYPE_INFO in_info = { MFMediaType_Audio, MFAudioFormat_PCM };
    MFT_REGISTER_TYPE_INFO out_info = { MFMediaType_Audio, MFAudioFormat_AAC };
    IMFActivate **found = NULL;
    UINT32 count = 0;
    HRESULT hr = mft_enum_ex(MFT_CATEGORY_AUDIO_ENCODER, MFT_ENUM_FLAG_SYNCMFT | MFT_ENUM_FLAG_LOCALMFT | MFT_ENUM_FLAG_SORTANDFILTER,
                             &in_info, &out_info, &found, &count);
    if (FAILED(hr) || count == 0) {
        if (found) co_task_mem_free(found);
        if (message && message_size) snprintf(message, message_size, "Windows on this PC has no AAC encoder (0x%08lX, %u found)",
                                              (unsigned long)hr, (unsigned)count);
        return 1;
    }
    IMFTransform *transform = NULL;
    hr = IMFActivate_ActivateObject(found[0], &deckie_iid_transform, (void **)&transform);
    for (UINT32 i = 0; i < count; i++) IMFActivate_Release(found[i]);
    co_task_mem_free(found);
    if (FAILED(hr) || !transform) return say(message, message_size, 1, "Windows' AAC encoder could not be started", hr);

    // The output first (the encoder wants it so), then the input.
    IMFMediaType *type = NULL;
    hr = mf_create_media_type(&type);
    if (FAILED(hr)) { IMFTransform_Release(transform); return say(message, message_size, 2, "Windows could not describe the sound", hr); }
    IMFMediaType_SetGUID(type, &MF_MT_MAJOR_TYPE, &MFMediaType_Audio);
    IMFMediaType_SetGUID(type, &MF_MT_SUBTYPE, &MFAudioFormat_AAC);
    IMFMediaType_SetUINT32(type, &MF_MT_AUDIO_BITS_PER_SAMPLE, 16);
    IMFMediaType_SetUINT32(type, &MF_MT_AUDIO_SAMPLES_PER_SECOND, sample_rate);
    IMFMediaType_SetUINT32(type, &MF_MT_AUDIO_NUM_CHANNELS, channels);
    IMFMediaType_SetUINT32(type, &MF_MT_AUDIO_AVG_BYTES_PER_SECOND, bytes_per_second);
    IMFMediaType_SetUINT32(type, &MF_MT_AAC_PAYLOAD_TYPE, 0);
    IMFMediaType_SetUINT32(type, &MF_MT_AAC_AUDIO_PROFILE_LEVEL_INDICATION, 0x29);
    hr = IMFTransform_SetOutputType(transform, 0, type, 0);
    IMFMediaType_Release(type);
    type = NULL;
    if (FAILED(hr)) { IMFTransform_Release(transform); return say(message, message_size, 2, "Windows' AAC encoder would not make this AAC", hr); }
    hr = mf_create_media_type(&type);
    if (FAILED(hr)) { IMFTransform_Release(transform); return say(message, message_size, 2, "Windows could not describe the sound", hr); }
    IMFMediaType_SetGUID(type, &MF_MT_MAJOR_TYPE, &MFMediaType_Audio);
    IMFMediaType_SetGUID(type, &MF_MT_SUBTYPE, &MFAudioFormat_PCM);
    IMFMediaType_SetUINT32(type, &MF_MT_AUDIO_BITS_PER_SAMPLE, 16);
    IMFMediaType_SetUINT32(type, &MF_MT_AUDIO_SAMPLES_PER_SECOND, sample_rate);
    IMFMediaType_SetUINT32(type, &MF_MT_AUDIO_NUM_CHANNELS, channels);
    IMFMediaType_SetUINT32(type, &MF_MT_AUDIO_BLOCK_ALIGNMENT, channels * 2);
    IMFMediaType_SetUINT32(type, &MF_MT_AUDIO_AVG_BYTES_PER_SECOND, sample_rate * channels * 2);
    hr = IMFTransform_SetInputType(transform, 0, type, 0);
    IMFMediaType_Release(type);
    if (FAILED(hr)) { IMFTransform_Release(transform); return say(message, message_size, 2, "Windows' AAC encoder would not take this sound", hr); }

    MFT_OUTPUT_STREAM_INFO info;
    memset(&info, 0, sizeof(info));
    hr = IMFTransform_GetOutputStreamInfo(transform, 0, &info);
    if (FAILED(hr)) { IMFTransform_Release(transform); return say(message, message_size, 2, "Windows' AAC encoder did not say its output", hr); }
    IMFTransform_ProcessMessage(transform, MFT_MESSAGE_NOTIFY_BEGIN_STREAMING, 0);
    IMFTransform_ProcessMessage(transform, MFT_MESSAGE_NOTIFY_START_OF_STREAM, 0);

    deckie_mf_aac *e = (deckie_mf_aac *)calloc(1, sizeof(deckie_mf_aac));
    if (!e) { IMFTransform_Release(transform); return say(message, message_size, 2, "not enough memory for the encoder", E_OUTOFMEMORY); }
    e->transform = transform;
    e->rate = sample_rate;
    e->channels = channels;
    e->frequency_index = index;
    e->output_size = info.cbSize;
    e->provides_samples = (info.dwFlags & (MFT_OUTPUT_STREAM_PROVIDES_SAMPLES | MFT_OUTPUT_STREAM_CAN_PROVIDE_SAMPLES)) != 0;
    *out = e;
    return 0;
}

int deckie_mf_aac_encode(deckie_mf_aac *e, const int16_t *pcm, uint32_t frames, deckie_mf_bytes *out,
                         char *message, size_t message_size) {
    if (!e || frames == 0) return 0;
    co_initialize(NULL, COINIT_MULTITHREADED);
    DWORD length = frames * e->channels * 2;
    IMFMediaBuffer *buffer = NULL;
    IMFSample *sample = NULL;
    HRESULT hr = mf_create_memory_buffer(length, &buffer);
    if (FAILED(hr)) return say(message, message_size, 2, "Windows could not take the sound", hr);
    BYTE *bytes = NULL;
    hr = IMFMediaBuffer_Lock(buffer, &bytes, NULL, NULL);
    if (FAILED(hr)) { IMFMediaBuffer_Release(buffer); return say(message, message_size, 2, "Windows could not take the sound", hr); }
    memcpy(bytes, pcm, length);
    IMFMediaBuffer_Unlock(buffer);
    IMFMediaBuffer_SetCurrentLength(buffer, length);
    hr = mf_create_sample(&sample);
    if (FAILED(hr)) { IMFMediaBuffer_Release(buffer); return say(message, message_size, 2, "Windows could not take the sound", hr); }
    IMFSample_AddBuffer(sample, buffer);
    IMFMediaBuffer_Release(buffer);
    LONGLONG duration = (LONGLONG)frames * 10000000 / e->rate;
    IMFSample_SetSampleTime(sample, e->time);
    IMFSample_SetSampleDuration(sample, duration);
    e->time += duration;
    hr = IMFTransform_ProcessInput(e->transform, 0, sample, 0);
    if (hr == MF_E_NOTACCEPTING) {
        int r = take_output(e, out, message, message_size);
        if (r != 0) { IMFSample_Release(sample); return r; }
        hr = IMFTransform_ProcessInput(e->transform, 0, sample, 0);
    }
    IMFSample_Release(sample);
    if (FAILED(hr)) return say(message, message_size, 2, "Windows' AAC encoder would not take the sound", hr);
    return take_output(e, out, message, message_size);
}

int deckie_mf_aac_finish(deckie_mf_aac *e, deckie_mf_bytes *out, char *message, size_t message_size) {
    if (!e) return 0;
    co_initialize(NULL, COINIT_MULTITHREADED);
    IMFTransform_ProcessMessage(e->transform, MFT_MESSAGE_NOTIFY_END_OF_STREAM, 0);
    IMFTransform_ProcessMessage(e->transform, MFT_MESSAGE_COMMAND_DRAIN, 0);
    return take_output(e, out, message, message_size);
}

void deckie_mf_aac_close(deckie_mf_aac *e) {
    if (!e) return;
    if (e->transform) {
        IMFTransform_ProcessMessage(e->transform, MFT_MESSAGE_NOTIFY_END_STREAMING, 0);
        IMFTransform_Release(e->transform);
    }
    free(e);
}

void deckie_mf_bytes_free(deckie_mf_bytes *b) {
    if (!b) return;
    free(b->bytes);
    b->bytes = NULL;
    b->count = 0;
    b->capacity = 0;
}

#else

#include <stdio.h>
#include <string.h>

int deckie_mf_decode(const uint16_t *path, deckie_mf_audio *out, char *message, size_t message_size) {
    (void)path;
    memset(out, 0, sizeof(*out));
    if (message && message_size) snprintf(message, message_size, "Media Foundation is part of Windows only");
    return 1;
}

void deckie_mf_free(deckie_mf_audio *audio) { (void)audio; }

int deckie_mf_aac_open(uint32_t sample_rate, uint32_t channels, uint32_t bytes_per_second, deckie_mf_aac **out,
                       char *message, size_t message_size) {
    (void)sample_rate; (void)channels; (void)bytes_per_second;
    *out = NULL;
    if (message && message_size) snprintf(message, message_size, "Media Foundation is part of Windows only");
    return 1;
}

int deckie_mf_aac_encode(deckie_mf_aac *encoder, const int16_t *pcm, uint32_t frames, deckie_mf_bytes *out,
                         char *message, size_t message_size) {
    (void)encoder; (void)pcm; (void)frames; (void)out; (void)message; (void)message_size;
    return 2;
}

int deckie_mf_aac_finish(deckie_mf_aac *encoder, deckie_mf_bytes *out, char *message, size_t message_size) {
    (void)encoder; (void)out; (void)message; (void)message_size;
    return 0;
}

void deckie_mf_aac_close(deckie_mf_aac *encoder) { (void)encoder; }

void deckie_mf_bytes_free(deckie_mf_bytes *bytes) { (void)bytes; }

#endif
