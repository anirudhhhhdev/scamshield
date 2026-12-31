export const SAMPLES: { label: string; text: string; sender?: string }[] = [
  { label: "KYC block", sender: "+91 70112 23344",
    text: "Dear SBI customer, your YONO account will be blocked today due to pending KYC. Update PAN immediately: http://sbi-kyc-verify.xyz/login" },
  { label: "OLX buyer", text: "Hi, I am the buyer for your sofa. I sent a collect request of Rs 8,500 from sbi.refund24@ybl. Please accept and enter UPI PIN to receive money." },
  { label: "Task job", text: "Hello! Part time job, earn Rs 3,000 daily by liking YouTube videos. Join our telegram https://t.me/earn_club21 now, limited seats." },
  { label: "Bank OTP", sender: "VM-HDFCBK",
    text: "482913 is your OTP for a transaction of Rs 2,340.00 at Swiggy on HDFC Bank card XX4410. Valid for 10 mins. Do not share it with anyone." },
  { label: "Delivery", sender: "JD-DLVRY",
    text: "Your Myntra order #OD4412098812 is out for delivery today. The delivery agent will call you before arriving." },
  { label: "Fake e-mail", text: "Subject: Account suspended\nDear customer, unusual activity was found in your Amazon account. Reply to amazon.support@gmail.com with your password within 24 hours or your account will be closed." },
  { label: "తెలుగు లాటరీ", text: "అభినందనలు! మీరు రూ.25 లక్షల లాటరీ గెలుచుకున్నారు. ప్రాసెసింగ్ ఫీజు రూ.5000 చెల్లించండి: 9876543210" },
  { label: "हिन्दी KYC", text: "आपका SBI खाता आज बंद हो जाएगा। तुरंत KYC अपडेट करें: http://sbi-kyc-verify.xyz" },
  { label: "Shop offer", text: "Big Weekend Sale at Reliance Trends! Flat 40% off on winter wear this Saturday and Sunday at your nearest store. T&C apply." },
];

/** Live analysis waits this long after the last key press, and only for messages this long (B12). */
export const DEBOUNCE_MS = 700;
export const MIN_LIVE_CHARS = 15;
