// Test driver, compiled only into the separate runner that tools/driver.py links. It presses pad buttons to follow the
// course and reads, but never writes, the game memory. Addresses are those of SLPM-65268 version 1.01.
// PS2_DRIVE_FROM=FRAME starts it, PS2_DRIVE_LOG=FILE receives the buttons as an input route and the state as comments.
void test_drive() {
    static const char *from_text = std::getenv("PS2_DRIVE_FROM");
    if (!from_text) return;
    static const std::uint64_t from = std::strtoull(from_text, nullptr, 10);
    static const float top = std::getenv("PS2_DRIVE_TOP") ? std::strtof(std::getenv("PS2_DRIVE_TOP"), nullptr) : 1e9f;
    static const float ahead = std::getenv("PS2_DRIVE_AHEAD") ? std::strtof(std::getenv("PS2_DRIVE_AHEAD"), nullptr) : 24.0f;
    static const float grip = std::getenv("PS2_DRIVE_GRIP") ? std::strtof(std::getenv("PS2_DRIVE_GRIP"), nullptr) : 0.0028f;
    static std::FILE *log = std::getenv("PS2_DRIVE_LOG") ? std::fopen(std::getenv("PS2_DRIVE_LOG"), "w") : nullptr;
    if (g_frames < from) return;
    const auto f32 = [](std::uint32_t a) { const std::uint32_t w = ld32(a); float f; std::memcpy(&f, &w, 4); return f; };
    const auto s16 = [](std::uint32_t a) { return static_cast<std::int16_t>(ld32(a & ~3u) >> ((a & 2u) * 8u)); };
    const auto valid = [](std::uint32_t a) { return a >= 0x100000u && a < 0x2000000u && (a & 3u) == 0; };
    const std::uint32_t car = ld32(0x2D7EC0u), course = ld32(0x2D7ECCu);
    constexpr const char *names[4] = {"left", "right", "cross", "square"};
    constexpr std::uint16_t masks[4] = {0x0080, 0x0020, 0x4000, 0x8000};
    static bool held[4];
    static std::uint64_t since[4];
    static float last_x = 0, last_z = 0, last_error = 0;
    bool want[4] = {};
    if (valid(car) && valid(course)) {
        const std::uint32_t path = ld32(course + 0x34u);  // the centre line; the two after it are the road edges
        const int count = s16(course + 0x34u + 0x14u), goal = s16(course + 0x1AAu), start = s16(course + 0x1A8u);
        const int div = s16(car + 0x17B4u), way = goal >= start ? 1 : -1;
        const float x = f32(car + 0x16D0u), z = f32(car + 0x16D8u);
        const float dx = x - last_x, dz = z - last_z, speed = std::sqrt(dx * dx + dz * dz);
        last_x = x;
        last_z = z;
        // A reversed course counts its divisions from the far end of the path.
        const bool reversed = (ld32(course + 0x1D4u) >> 16 & 255u) != 0;
        const auto point = [&](int d) { return path + 12u * static_cast<std::uint32_t>(std::clamp(reversed ? count - 1 - d : d, 0, count - 1)); };
        const auto heading = [&](int a, int b) { return std::atan2(f32(point(b)) - f32(point(a)), f32(point(b) + 8) - f32(point(a) + 8)); };
        const auto wrap = [](float a) { return std::remainder(a, 6.2831853f); };
        if (valid(path) && count > 8) {
            // Aim at the first path point far enough ahead for the present speed.
            const float reach = std::max(8.0f, speed * ahead);
            int aim = div + way;
            for (int n = 0; n < 60; ++n, aim += way) {
                const float ax = f32(point(aim)) - x, az = f32(point(aim) + 8) - z;
                if (ax * ax + az * az > reach * reach) break;
            }
            const float moving = std::atan2(dx, dz);
            const float target = std::atan2(f32(point(aim)) - x, f32(point(aim) + 8) - z);
            const float error = speed > 0.02f ? wrap(target - moving) : 0.0f;
            const float steer = error + 4.0f * (error - last_error);
            last_error = error;
            // The sharpest turn within the braking distance limits the speed.
            float bend = 0;
            for (int n = 0; n < 90; ++n) {
                const int a = div + way * n;
                const float gone = std::hypot(f32(point(a)) - x, f32(point(a) + 8) - z);
                if (gone > speed * 70.0f + 10.0f) break;
                const int wide = 6 * way;
                const float length = std::hypot(f32(point(a + wide)) - f32(point(a)), f32(point(a + wide) + 8) - f32(point(a) + 8));
                if (length > 0.1f) bend = std::max(bend, std::fabs(wrap(heading(a, a + wide) - heading(a - wide, a))) / length);
            }
            const float limit = std::min(top, std::sqrt(grip / std::max(bend, 0.0008f)));
            // Short taps for small errors, a hold for large ones.
            const float size = std::fabs(steer);
            const bool turn = size > 0.12f || (size > 0.02f && g_frames % 6u < static_cast<unsigned>(size * 50.0f));
            want[0] = turn && steer > 0;
            want[1] = turn && steer < 0;
            want[2] = speed < limit;
            want[3] = speed > limit * 1.12f;
            if (log && g_frames % 20u == 0)
                std::fprintf(log, "# %llu div %d/%d goal %d check %d at %.1f %.1f speed %.3f limit %.3f error %.3f bump %u time-up %u goal-in %u\n",
                             static_cast<unsigned long long>(g_frames), div, count, goal, s16(car + 0x17AEu), x, z, speed, limit, error,
                             ld32(car + 0x17A4u), ld32(0x2D7ED0u) & 255u, ld32(0x2D7ED4u) & 255u);
        }
    }
    static const std::uint64_t until = std::getenv("PS2_DRIVE_TO") ? std::strtoull(std::getenv("PS2_DRIVE_TO"), nullptr, 10) : UINT64_MAX;
    if (g_frames > until) return;
    std::uint16_t mask = 0;
    for (int b = 0; b < 4; ++b) {
        if (g_frames == until) want[b] = false;
        if (want[b]) mask |= masks[b];
        if (want[b] == held[b]) continue;
        if (want[b]) since[b] = g_frames;
        else if (log) std::fprintf(log, "%llu:%s:%llu\n", static_cast<unsigned long long>(since[b]), names[b], static_cast<unsigned long long>(g_frames - since[b]));
        held[b] = want[b];
    }
    if (log) std::fflush(log);
    set_pad_buttons(mask, 0);
}
