// Mapping 50 official OJT partner organizations to their original JD PDF files
export const ORG_JD_PDF_BY_NAME: Record<string, string> = {
  "Đài Phát thanh và Truyền hình Thành phố Hồ Chí Minh (HTV)": "/org-jds/org-01.pdf",
  "Công ty TNHH Phần mềm FPT Hồ Chí Minh (FPT Software HCM)": "/org-jds/org-02.pdf",
  "JW Marriott Phu Quoc Emerald Bay Resort & Spa": "/org-jds/org-03.pdf",
  "Công ty Cổ phần Chứng khoán FPT – CN TPHCM (FPTS)": "/org-jds/org-04.pdf",
  "Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học FPT tại TP.HCM": "/org-jds/org-05.pdf",
  "Phòng Marketing & Tuyển sinh Online – FPTU HCM": "/org-jds/org-06.pdf",
  "NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)": "/org-jds/org-07.pdf",
  "CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING": "/org-jds/org-08.pdf",
  "Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT": "/org-jds/org-09.pdf",
  "AI-Cybersecurity (AIC) Lab": "/org-jds/org-10.pdf",
  "AiTA Lab": "/org-jds/org-11.pdf",
  "Khách sạn Nikko Sài Gòn": "/org-jds/org-12.pdf",
  "CÔNG TY CỔ PHẦN TECHLAB": "/org-jds/org-13.pdf",
  "Building System and Diagnostics Pte Ltd (BSD)": "/org-jds/org-14.pdf",
  "CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV": "/org-jds/org-15.pdf",
  "CÔNG TY TNHH EASTBAY": "/org-jds/org-16.pdf",
  "CÔNG TY CỔ PHẦN NHÀ ANN HOME": "/org-jds/org-17.pdf",
  "CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ NGUYÊN SỐ": "/org-jds/org-18.pdf",
  "Cathay Life Insurance Company": "/org-jds/org-19.pdf",
  "PRIME REAL ESTATE": "/org-jds/org-20.pdf",
  "CTY TNHH TRUYỀN THÔNG HELIOS TALENT": "/org-jds/org-21.pdf",
  "CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU": "/org-jds/org-22.pdf",
  "Công Ty Cổ Phần Sài Gòn Lab": "/org-jds/org-23.pdf",
  "Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT": "/org-jds/org-24.pdf",
  "PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR": "/org-jds/org-25.pdf",
  "CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN": "/org-jds/org-26.pdf",
  "Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc": "/org-jds/org-27.pdf",
  "Thập Cốc Nông Lâm": "/org-jds/org-28.pdf",
  "CÔNG TY CỔ PHẦN GIÁO DỤC YOLA": "/org-jds/org-29.pdf",
  "CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ (TEKY HOLDINGS)": "/org-jds/org-30.pdf",
  "Ohdzee Studio": "/org-jds/org-31.pdf",
  "TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM": "/org-jds/org-32.pdf",
  "CÔNG TY TNHH KV PRODUCTION": "/org-jds/org-33.pdf",
  "CÔNG TY TNHH PICARE VIET NAM": "/org-jds/org-34.pdf",
  "CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT (FPT Online)": "/org-jds/org-35.pdf",
  "CÔNG TY TNHH FPT IS": "/org-jds/org-36.pdf",
  "CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN REVOLAND": "/org-jds/org-37.pdf",
  "Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)": "/org-jds/org-38.pdf",
  "Công ty TNHH Pick Up": "/org-jds/org-39.pdf",
  "CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN THÔNG ÂU LẠC (ALTA MEDIA)": "/org-jds/org-40.pdf",
  "CÔNG TY TNHH QUINGROUP": "/org-jds/org-41.pdf",
  "RECS Lab": "/org-jds/org-42.pdf",
  "Công ty Cổ phần Chứng khoán SSI": "/org-jds/org-43.pdf",
  "NGÂN HÀNG TMCP NAM Á": "/org-jds/org-44.pdf",
  "Công ty TNHH Digitalcare.vn": "/org-jds/org-45.pdf",
  "HCL GUVI": "/org-jds/org-46.pdf",
  "Công ty TNHH Dịch vụ Thương mại Giải trí P Media": "/org-jds/org-47.pdf",
  "HyperDataLab": "/org-jds/org-48.pdf",
  "Công ty TNHH Rigel Tech": "/org-jds/org-49.pdf",
  "Công ty Cổ phần Viet Dynamic": "/org-jds/org-50.pdf",
}

export function getOrgJdPdfUrl(organizationName?: string | null): string | null {
  if (!organizationName) return null
  const key = organizationName.trim()
  if (ORG_JD_PDF_BY_NAME[key]) return ORG_JD_PDF_BY_NAME[key]
  const low = key.toLowerCase()
  const found = Object.entries(ORG_JD_PDF_BY_NAME).find(([k]) => {
    const kl = k.toLowerCase()
    return kl.includes(low) || low.includes(kl.split('(')[0].trim())
  })
  return found ? found[1] : null
}
