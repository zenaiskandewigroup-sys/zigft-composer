# Palet Warna Global: ZIGFT Editorial Sand & Charcoal System
PAL_SAND = (239, 235, 227, 255)        # #EFEBE3 - Kanvas utama
PAL_STONE = (230, 224, 213, 255)       # #E6E0D5 - Panel sekunder / split
PAL_ALABASTER = (248, 246, 241, 255)   # #F8F6F1 - Kartu konten bersih
PAL_IVORY = (253, 252, 249, 255)       # #FDFCF9 - Kartu highlight unggulan
PAL_TAUPE_LINE = (206, 199, 186, 255)  # #CEC7BA - Garis pembatas arsitektural
PAL_INK = (24, 23, 21, 255)            # #181715 - Tinta utama & tombol CTA
PAL_UMBER = (75, 72, 66, 255)          # #4B4842 - Teks subheadline & deskripsi
PAL_OLIVE = (86, 89, 60, 255)          # #56593C - Aksen utama studio
PAL_OLIVE_TINT = (228, 230, 218, 255)  # #E4E6DA - Latar badge / ikon lembut
PAL_OFFWHITE = (248, 246, 242, 255)    # #F8F6F2 - Teks di atas tombol gelap
PAL_TERRA = (168, 68, 58, 255)         # #A8443A - Aksen masalah (editorial terracotta)
PAL_BLUSH = (246, 235, 232, 255)       # #F6EBE8 - Latar kartu masalah

BUSINESS_PRESETS = {
    "arsitek": {
        "pricing_mode": "tiers",
        "template_id": "editorial_arch",
        "creative_type": "portfolio",
        "ratio": "4:5",
        "headline": "Website yang setara dengan kualitas karya Anda.",
        "subheadline": "Website profesional untuk studio arsitektur & interior",
        "domain": "v0-zigft.vercel.app",
        "cta": "Cek Link di Bio",
        "p1_label": "1 halaman",
        "p1_price": "Rp2.500.000",
        "p2_label": "Hingga 5 halaman",
        "p2_price": "Rp5.500.000",
        "p3_label": "Hingga 8 halaman",
        "p3_price": "Rp9.500.000",
    },
    "interior": {
        "pricing_mode": "tiers",
        "template_id": "gallery_frame",
        "creative_type": "portfolio",
        "ratio": "4:5",
        "headline": "Portofolio interior mewah yang meyakinkan klien.",
        "subheadline": "Website eksklusif untuk studio desain interior & kontraktor",
        "domain": "v0-zigft.vercel.app",
        "cta": "Cek Link di Bio",
        "p1_label": "1 halaman",
        "p1_price": "Rp2.500.000",
        "p2_label": "Hingga 5 halaman",
        "p2_price": "Rp5.500.000",
        "p3_label": "Hingga 8 halaman",
        "p3_price": "Rp9.500.000",
    },
    "wo": {
        "pricing_mode": "single_promo",
        "template_id": "split_showcase",
        "creative_type": "cta",
        "ratio": "4:5",
        "headline": "Landing Page Wedding Organizer Siap Closing.",
        "subheadline": "Tampilkan paket pernikahan & galeri klien lebih elegan",
        "domain": "v0-zigft.vercel.app",
        "cta": "Cek Link di Bio",
        "promo_desc": "Landing Page Kilat Terima Beres",
        "promo_price": "Rp350.000",
    },
    "furnitur": {
        "pricing_mode": "single_promo",
        "template_id": "editorial_arch",
        "creative_type": "portfolio",
        "ratio": "4:5",
        "headline": "Katalog Furnitur Custom Lebih Berkelas.",
        "subheadline": "Landing page kilat untuk workshop & vendor furnitur modern",
        "domain": "v0-zigft.vercel.app",
        "cta": "Cek Link di Bio",
        "promo_desc": "Landing Page Kilat Terima Beres",
        "promo_price": "Rp350.000",
    },
}

CREATIVE_PRESETS = {
    "pricelist": {
        "template": "pricelist_board",
        "ratio": "4:5",
        "headline": "Daftar Paket & Investasi Website Studio.",
        "sub": "Pilih paket sesuai skala proyek dan kebutuhan bisnis Anda",
        "cta": "Konsultasi via Link Bio",
        "extra": "Desain eksklusif & mobile-friendly (siap dibuka dari IG)\nGratis setup link & tombol langsung ke WhatsApp\nGaleri foto proyek / katalog tertata rapi\nPengerjaan kilat & revisi sampai siap tayang",
    },
    "process": {
        "template": "workflow_steps",
        "ratio": "4:5",
        "headline": "Alur Pengerjaan Website di ZIGFT Studio.",
        "sub": "Proses terstruktur dari diskusi awal hingga website siap online",
        "cta": "Mulai Konsultasi",
        "extra": "",
    },
    "edu": {
        "template": "carousel_edu",
        "ratio": "4:5",
        "headline": "Kenapa Akun IG Saja Belum Cukup untuk Meyakinkan Klien?",
        "sub": "3 alasan studio profesional wajib memiliki website portofolio",
        "cta": "Lihat Contoh Website",
        "extra": "Klien B2B menilai kredibilitas studio dari tampilan website sebelum menghubungi.\nPostingan feed cepat tenggelam, sedangkan website menata karya terbaik secara permanen.\nSatu link profesional di bio memudahkan klien melihat paket & langsung chat WhatsApp.",
    },
    "features": {
        "template": "feature_checklist",
        "ratio": "4:5",
        "headline": "Standar Website Profesional dari ZIGFT Studio.",
        "sub": "Dirancang khusus agar calon klien yakin sejak klik pertama",
        "cta": "Cek Demo Website",
        "extra": "Struktur portofolio & katalog rapi yang meningkatkan kepercayaan calon klien\nDesain responsif yang nyaman dibuka langsung dari link bio Instagram\nTombol konsultasi terhubung otomatis ke nomor WhatsApp bisnis Anda\nPengerjaan terarah dengan panduan materi & revisi hingga siap tayang",
    },
    "faq": {
        "template": "faq_board",
        "ratio": "4:5",
        "headline": "Pertanyaan yang Sering Ditanyakan Klien.",
        "sub": "Informasi seputar pengerjaan, domain, dan revisi",
        "cta": "Tanya via WhatsApp",
        "extra": "Berapa lama proses pembuatan website? | Landing page selesai dalam 2–4 hari kerja, sedangkan website studio multi-halaman 5–10 hari kerja.\nApakah sudah termasuk link siap pakai & tombol WhatsApp? | Ya, website langsung online dengan link siap pasang di bio IG serta tombol chat WhatsApp.\nBagaimana jika saya belum punya materi teks atau desain? | Tim ZIGFT bantu menyusun struktur halaman & copywriting, Anda cukup kirim foto karya/produk.",
    },
    "promo_slot": {
        "template": "announcement_promo",
        "ratio": "4:5",
        "headline": "Slot Pengerjaan Website Bulan Ini Dibuka.",
        "sub": "Tingkatkan citra profesional studio & bisnis Anda sekarang",
        "cta": "Amankan Slot Anda",
        "extra": "",
    },
    "testimoni": {
        "template": "client_proof",
        "ratio": "4:5",
        "headline": "Tampilan website jauh lebih rapi dan memudahkan calon klien melihat portofolio proyek kami.",
        "sub": "Principal Studio — Klien ZIGFT Studio",
        "cta": "Cek Portofolio Lengkap",
        "extra": "",
    },
    "highlight": {
        "template": "highlight_cover",
        "ratio": "1:1",
        "headline": "PRICE LIST",
        "sub": "Cover Sorotan Profil Instagram",
        "cta": "",
        "extra": "",
    },
    "portfolio": {
        "template": "editorial_arch",
        "ratio": "4:5",
        "headline": "Website yang setara dengan kualitas karya Anda.",
        "sub": "Website profesional untuk studio arsitektur & interior",
        "cta": "Cek Link di Bio",
        "extra": "",
    },
    "problem": {
        "template": "before_after",
        "ratio": "4:5",
        "headline": "Karya Bagus Butuh Rumah Digital yang Layak.",
        "sub": "Satukan portofolio, layanan, dan kontak dalam satu tampilan berkelas",
        "cta": "Lihat Solusinya",
        "extra": "",
    },
    "cta": {
        "template": "split_showcase",
        "ratio": "4:5",
        "headline": "Siap Tingkatkan Kredibilitas Bisnis Anda?",
        "sub": "Cek demo website dan paket lengkap kami sekarang",
        "cta": "Cek Link di Bio",
        "extra": "",
    },
}
