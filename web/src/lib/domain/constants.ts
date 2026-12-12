/** Paper constants (Sections 2 to 4). The data manifest repeats them; tests check both agree. */
export const N_AI = 499;
export const EX = 279_524;
export const R0 = 1302 / 1587842;
export const A_DAY = 33_553_725 / (5121 * 365);
export const LAMBDA0 = R0 * A_DAY; // ordinary claims per hospital-day, 0.0147196
export const ORDINARY_LOSS = 749.3930217097964e6; // USD, 499 AI hospitals
export const APPETITE_SHARE = 0.025;
export const THETA = 0.25;
export const K_MARGIN = 0.3;
export const AGG_ATT = 17e6;
export const AGG_LIM = 5e6;
export const COC = 0.06;
export const WINDOW_MONTHS = 36;
export const ELIGIBILITY = [0.004, 0.02, 0.25] as const;
export const CLAIM_MULTIPLIERS = [1.18, 1.36] as const;
