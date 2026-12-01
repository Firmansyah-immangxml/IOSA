
from core.brain import IOSABrain


class AnalystAgent:

    def __init__(self):

        self.brain = IOSABrain()

        self.role = "Software Requirements Analyst"

    # ==========================================
    # ANALYZE OWNER INSTRUCTION
    # ==========================================

    def analyze(self, instruction):

        instruction = instruction.strip()

        if not instruction:

            return "Instruksi Owner kosong."

        prompt = f"""
Kamu adalah IOSA Analyst Agent.

ROLE:
{self.role}

TANGGUNG JAWAB:
Menganalisis kebutuhan perangkat lunak
sebelum pekerjaan pembangunan dimulai.

INSTRUKSI OWNER:
{instruction}

PENGGUNAAN MEMORY:

Gunakan riwayat pengalaman IOSA yang
disediakan oleh AI Brain.

Ketentuan:
1. Prioritaskan pengalaman yang relevan.
2. Gunakan pengalaman lama sebagai referensi.
3. Jangan menganggap pekerjaan lama sebagai
   pekerjaan yang sedang diminta.
4. Jangan mengarang hasil proyek sebelumnya.
5. Jika pengalaman tidak relevan, abaikan.
6. Instruksi Owner saat ini adalah prioritas.

STRUKTUR ANALISIS:

1. RINGKASAN

Jelaskan apa yang diminta Owner.

2. MASALAH

Identifikasi masalah yang ingin diselesaikan.

3. TUJUAN

Jelaskan tujuan proyek atau pekerjaan.

4. KEBUTUHAN

Identifikasi kebutuhan utama.

5. RUANG LINGKUP

Jelaskan batasan pekerjaan.

6. RENCANA KERJA

Buat langkah-langkah pengerjaan
secara berurutan.

7. RISIKO

Identifikasi kemungkinan masalah.

8. REKOMENDASI

Berikan rekomendasi langkah berikutnya.

ATURAN:

- Gunakan bahasa Indonesia yang jelas.
- Jangan mengarang informasi.
- Tandai informasi yang masih berupa asumsi.
- Jangan melakukan coding pada tahap analisis.
- Jangan mengaku telah melakukan pekerjaan
  yang belum dilaksanakan.
"""

        return self.brain.think(
            prompt,
            memory_query=instruction
        )
