// Test driver, compiled only into the separate runner that tools/driver.py links. It presses pad buttons to follow a
// line from tools/racing_line.py and reads, but never writes, the game memory. Addresses are those of SLPM-65268
// version 1.01.
//   PS2_DRIVE_FROM=FRAME   start driving; PS2_DRIVE_TO=FRAME stops
//   PS2_DRIVE_LINE=FILE    x, z and speed for each point of the line
//   PS2_DRIVE_PACE=NUMBER  scales the speeds of the line (1)
//   PS2_DRIVE_LOG=FILE     receives the buttons as an input route, and the state every 20 frames as comments
//   PS2_DRIVE_TRACE=FILE   receives the state in every frame
//
// How this game steers with the d-pad: the steering value moves 5% of the way to its target every frame, the car's body
// turns in proportion to it and slower the faster it goes, and the path follows the body some 15 frames later. So each frame the
// driver simulates a set of button sequences and takes the first button of the one that stays closest to the line.
struct DrivePoint { float x, z, speed; };
struct DriveCar { float x, z, body, path, steer, speed; };

float drive_wrap(float a) { return std::remainder(a, 6.2831853f); }

const char *drive_env(const char *name, const char *otherwise) {
    const char *value = std::getenv(name);
    return value ? value : otherwise;
}

float drive_cost(const std::vector<DrivePoint> &line, int at, DriveCar c, int first, int switch_at, int second) {
    constexpr float kFull = 0.95f, kTurn = 0.019f, kFollow = 0.068f;
    float cost = 0;
    const int last = static_cast<int>(line.size()) - 2;
    for (int n = 0; n < 50; ++n) {
        c.steer += (static_cast<float>(n < switch_at ? first : second) * kFull - c.steer) * 0.05f;
        c.body += kTurn * c.steer / std::max(c.speed, 0.3f);
        c.path += drive_wrap(c.body - c.path) * kFollow;
        c.x += c.speed * std::sin(c.path);
        c.z += c.speed * std::cos(c.path);
        const auto ahead = [&](int i) { return (c.x - line[i].x) * (line[i + 1].x - line[i].x) + (c.z - line[i].z) * (line[i + 1].z - line[i].z); };
        while (at < last && ahead(at + 1) > 0) ++at;
        if (n % 3 != 2) continue;
        const float lx = line[at + 1].x - line[at].x, lz = line[at + 1].z - line[at].z, length = std::max(0.01f, std::hypot(lx, lz));
        const float off = ((c.x - line[at].x) * lz - (c.z - line[at].z) * lx) / length;
        const float turned = drive_wrap(c.path - std::atan2(lx, lz));
        cost += off * off + 12.0f * turned * turned + (std::fabs(off) > 2.5f ? 20.0f * (std::fabs(off) - 2.5f) : 0.0f);
    }
    return cost;
}

void test_drive() {
    static const char *from_text = std::getenv("PS2_DRIVE_FROM");
    if (!from_text) return;
    static const std::uint64_t from = std::strtoull(from_text, nullptr, 10);
    // A press is logged when it ends, so let go of everything on the last frame: a button still held there would be missing from the log.
    static const std::uint64_t end = g_options.max_frames > 2 ? g_options.max_frames - 2 : 99999999u;
    static const std::uint64_t until = std::min<std::uint64_t>(std::strtoull(drive_env("PS2_DRIVE_TO", "99999999"), nullptr, 10), end);
    static const float pace = std::strtof(drive_env("PS2_DRIVE_PACE", "1"), nullptr);
    static std::FILE *log = std::getenv("PS2_DRIVE_LOG") ? std::fopen(std::getenv("PS2_DRIVE_LOG"), "w") : nullptr;
    static std::FILE *trace = std::getenv("PS2_DRIVE_TRACE") ? std::fopen(std::getenv("PS2_DRIVE_TRACE"), "w") : nullptr;
    static const std::vector<DrivePoint> line = [] {
        std::vector<DrivePoint> points;
        if (std::FILE *f = std::fopen(drive_env("PS2_DRIVE_LINE", ""), "r")) {
            DrivePoint p;
            while (std::fscanf(f, "%f %f %f", &p.x, &p.z, &p.speed) == 3) points.push_back(p);
            std::fclose(f);
        }
        if (points.size() < 8) std::fprintf(stderr, "[drive] no line\n");
        return points;
    }();
    if (g_frames < from || g_frames > until || line.size() < 8) return;

    const auto f32 = [](std::uint32_t a) { const std::uint32_t w = ld32(a); float f; std::memcpy(&f, &w, 4); return f; };
    const auto s16 = [](std::uint32_t a) { return static_cast<int>(static_cast<std::int16_t>(ld32(a & ~3u) >> ((a & 2u) * 8u))); };
    const auto valid = [](std::uint32_t a) { return a >= 0x100000u && a < 0x2000000u && (a & 3u) == 0; };
    constexpr const char *names[4] = {"left", "right", "cross", "square"};
    constexpr std::uint16_t masks[4] = {0x0080, 0x0020, 0x4000, 0x8000};
    static bool held[4];
    static std::uint64_t since[4];
    static float last_x = 0, last_z = 0;
    static int at = -1;
    bool want[4] = {};
    const std::uint32_t car = ld32(0x2D7EC0u), rival = ld32(0x2D7EBCu), course = ld32(0x2D7ECCu);
    if (g_frames < until && valid(car) && valid(course)) {
        DriveCar c{f32(car + 0x16D0u), f32(car + 0x16D8u), std::atan2(f32(car + 0x1770u), f32(car + 0x1778u)), 0, f32(car + 0x25Cu), 0};
        const float dx = c.x - last_x, dz = c.z - last_z;
        last_x = c.x;
        last_z = c.z;
        c.speed = std::hypot(dx, dz);
        c.path = c.speed > 0.1f ? std::atan2(dx, dz) : c.body;
        if (c.speed < 5.0f) {  // otherwise the first look, or the car was put elsewhere
            const int size = static_cast<int>(line.size());
            const auto away = [&](int i) { return std::hypot(line[i].x - c.x, line[i].z - c.z); };
            const int low = at < 0 ? 0 : std::max(0, at - 10), high = at < 0 ? size - 2 : std::min(size - 2, at + 20);
            at = low;
            for (int i = low; i <= high; ++i)
                if (away(i) < away(at)) at = i;
            const float off = away(at), limit = pace * line[std::min(size - 1, at + 1)].speed;
            if (off > 40.0f) at = -1;
            int best = 0;
            float least = 1e30f;
            for (int first = -1; first <= 1 && at >= 0; ++first)
                for (const int switch_at : {3, 8, 15, 24, 36})
                    for (int second = -1; second <= 1; ++second) {
                        const float cost = drive_cost(line, std::max(0, at - 1), c, first, switch_at, second);
                        if (cost < least) least = cost, best = first;
                    }
            want[0] = best > 0;
            want[1] = best < 0;
            want[2] = c.speed < limit;
            want[3] = c.speed > limit * 1.04f;
            const int div = s16(car + 0x17B4u), ahead = valid(rival) ? s16(rival + 0x17B4u) : -1;
            const unsigned long long frame = g_frames;
            const unsigned bump = ld32(car + 0x17A4u), time_up = ld32(0x2D7ED0u) & 255u, goal = ld32(0x2D7ED4u) & 255u;
            if (trace)
                std::fprintf(trace, "%llu %d %.3f %.3f %.5f %.5f %.5f %.5f %.5f %.4f %d %d %u %.2f %d\n", frame, div, c.x, c.z, c.speed, c.path, c.body,
                             c.steer, f32(car + 0x268u), limit, best, want[2] ? 1 : want[3] ? -1 : 0, bump, off, ahead);
            if (log && g_frames % 20u == 0)
                std::fprintf(log, "# %llu div %d goal %d check %d at %.1f %.1f speed %.3f limit %.3f off %.1f cost %.0f bump %u rival %d time-up %u goal-in %u\n", frame, div,
                             s16(course + 0x1AAu), s16(car + 0x17AEu), c.x, c.z, c.speed, limit, off, least, bump, ahead, time_up, goal);
        }
    }
    std::uint16_t mask = 0;
    for (int b = 0; b < 4; ++b) {
        if (want[b]) mask |= masks[b];
        if (want[b] == held[b]) continue;
        if (want[b]) since[b] = g_frames;
        else if (log) std::fprintf(log, "%llu:%s:%llu\n", static_cast<unsigned long long>(since[b]), names[b], static_cast<unsigned long long>(g_frames - since[b]));
        held[b] = want[b];
    }
    if (log) std::fflush(log);
    set_pad_buttons(mask, 0);
}
