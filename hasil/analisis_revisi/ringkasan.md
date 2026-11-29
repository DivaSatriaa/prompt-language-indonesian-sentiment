# Ringkasan analisis revisi
Baris dobel dibuang: utama 0, P3 1200, 600 teks 3600, determinisme 0

## Macro-F1, 400 teks uji

| Model | Varian | ID | EN | CAMP | Tidak valid ID/EN/CAMP |
|---|---|---|---|---|---|
| Qwen3-4B | P1 | 0.842 [0.802, 0.880] | 0.801 [0.756, 0.842] | 0.842 [0.801, 0.880] | 0/0/0 |
| Qwen3-4B | P2 | 0.843 [0.803, 0.880] | 0.792 [0.746, 0.833] | 0.840 [0.799, 0.877] | 0/0/0 |
| Qwen3-4B | P3 | 0.808 [0.765, 0.848] | 0.789 [0.744, 0.831] | 0.791 [0.746, 0.834] | 0/0/0 |
| Gemma3-4B | P1 | 0.834 [0.791, 0.871] | 0.840 [0.800, 0.877] | 0.824 [0.782, 0.862] | 0/0/0 |
| Gemma3-4B | P2 | 0.852 [0.813, 0.888] | 0.836 [0.795, 0.872] | 0.846 [0.806, 0.881] | 0/0/0 |
| Gemma3-4B | P3 | 0.854 [0.816, 0.889] | 0.856 [0.819, 0.890] | 0.845 [0.806, 0.881] | 0/0/0 |
| Llama3.2-3B | P1 | 0.253 [0.232, 0.273] | 0.400 [0.361, 0.438] | 0.420 [0.382, 0.458] | 141/0/0 |
| Llama3.2-3B | P2 | 0.268 [0.247, 0.288] | 0.392 [0.360, 0.422] | 0.390 [0.357, 0.421] | 201/0/0 |
| Llama3.2-3B | P3 | 0.461 [0.428, 0.491] | 0.419 [0.369, 0.470] | 0.501 [0.447, 0.553] | 153/0/0 |
| Llama3.1-8B | P1 | 0.800 [0.756, 0.841] | 0.838 [0.799, 0.875] | 0.839 [0.798, 0.877] | 0/0/0 |
| Llama3.1-8B | P2 | 0.811 [0.769, 0.850] | 0.775 [0.733, 0.816] | 0.846 [0.805, 0.882] | 0/0/0 |
| Llama3.1-8B | P3 | 0.794 [0.748, 0.835] | 0.808 [0.766, 0.847] | 0.825 [0.783, 0.864] | 0/0/0 |

## Uji berpasangan (selisih macro-F1 [IK 95%], p Holm)

| Set | Model | Varian | ID-EN | ID-CAMP | EN-CAMP |
|---|---|---|---|---|---|
| uji400 | Gemma3-4B | P1 | -0.007 [-0.034, +0.020], 1.000 | +0.010 [-0.016, +0.035], 1.000 | +0.016 [-0.002, +0.037], 0.867 |
| uji400 | Gemma3-4B | P2 | +0.017 [-0.004, +0.039], 0.438 | +0.007 [-0.014, +0.027], 1.000 | -0.010 [-0.030, +0.009], 1.000 |
| uji400 | Gemma3-4B | P3 | -0.002 [-0.024, +0.018], 1.000 | +0.009 [-0.011, +0.031], 0.867 | +0.011 [-0.004, +0.028], 0.867 |
| uji400 | Llama3.1-8B | P1 | -0.038 [-0.074, -0.005], 0.326 | -0.039 [-0.067, -0.015], 0.007 | -0.001 [-0.031, +0.030], 0.572 |
| uji400 | Llama3.1-8B | P2 | +0.036 [-0.003, +0.072], 0.033 | -0.035 [-0.061, -0.010], 0.003 | -0.070 [-0.112, -0.027], 0.000 |
| uji400 | Llama3.1-8B | P3 | -0.014 [-0.053, +0.024], 0.884 | -0.032 [-0.065, +0.001], 0.884 | -0.018 [-0.041, +0.006], 0.289 |
| uji400 | Llama3.2-3B | P1 | -0.147 [-0.185, -0.108], 0.000 | -0.168 [-0.199, -0.134], 0.000 | -0.020 [-0.052, +0.010], 0.263 |
| uji400 | Llama3.2-3B | P2 | -0.125 [-0.155, -0.092], 0.000 | -0.122 [-0.154, -0.089], 0.000 | +0.002 [-0.010, +0.015], 0.727 |
| uji400 | Llama3.2-3B | P3 | +0.042 [-0.007, +0.091], 0.289 | -0.039 [-0.086, +0.009], 0.000 | -0.081 [-0.121, -0.043], 0.000 |
| uji400 | Qwen3-4B | P1 | +0.041 [+0.015, +0.070], 0.022 | +0.000 [-0.022, +0.022], 1.000 | -0.041 [-0.071, -0.014], 0.025 |
| uji400 | Qwen3-4B | P2 | +0.052 [+0.019, +0.086], 0.032 | +0.003 [-0.020, +0.026], 1.000 | -0.049 [-0.080, -0.019], 0.034 |
| uji400 | Qwen3-4B | P3 | +0.019 [-0.005, +0.045], 1.000 | +0.017 [-0.008, +0.044], 1.000 | -0.002 [-0.027, +0.022], 1.000 |
| baru600 | Gemma3-4B | P1 | -0.014 [-0.036, +0.006], 0.775 | +0.006 [-0.009, +0.021], 0.775 | +0.020 [+0.001, +0.041], 0.289 |
| baru600 | Gemma3-4B | P2 | -0.004 [-0.024, +0.016], 1.000 | -0.000 [-0.019, +0.018], 1.000 | +0.004 [-0.015, +0.023], 1.000 |
| baru600 | Llama3.1-8B | P1 | -0.034 [-0.062, -0.006], 0.525 | -0.028 [-0.053, -0.005], 0.296 | +0.006 [-0.015, +0.027], 1.000 |
| baru600 | Llama3.1-8B | P2 | +0.022 [-0.012, +0.056], 0.035 | -0.034 [-0.058, -0.010], 0.013 | -0.056 [-0.088, -0.022], 0.000 |
| baru600 | Llama3.2-3B | P1 | -0.136 [-0.167, -0.104], 0.000 | -0.143 [-0.173, -0.112], 0.000 | -0.007 [-0.030, +0.016], 0.442 |
| baru600 | Llama3.2-3B | P2 | -0.121 [-0.148, -0.093], 0.000 | -0.120 [-0.148, -0.092], 0.000 | +0.001 [-0.014, +0.016], 0.523 |
| baru600 | Qwen3-4B | P1 | +0.044 [+0.018, +0.070], 0.033 | -0.002 [-0.015, +0.011], 0.549 | -0.046 [-0.070, -0.024], 0.002 |
| baru600 | Qwen3-4B | P2 | +0.070 [+0.041, +0.100], 0.000 | +0.007 [-0.010, +0.024], 0.581 | -0.063 [-0.090, -0.037], 0.000 |
| gabungan1000 | Gemma3-4B | P1 | -0.011 [-0.028, +0.005], 0.511 | +0.008 [-0.006, +0.022], 0.459 | +0.019 [+0.005, +0.033], 0.087 |
| gabungan1000 | Gemma3-4B | P2 | +0.005 [-0.010, +0.019], 0.729 | +0.003 [-0.011, +0.016], 0.729 | -0.002 [-0.016, +0.012], 0.851 |
| gabungan1000 | Llama3.1-8B | P1 | -0.036 [-0.058, -0.014], 0.126 | -0.032 [-0.050, -0.015], 0.003 | +0.003 [-0.014, +0.021], 0.603 |
| gabungan1000 | Llama3.1-8B | P2 | +0.027 [+0.002, +0.052], 0.002 | -0.034 [-0.052, -0.017], 0.000 | -0.061 [-0.086, -0.035], 0.000 |
| gabungan1000 | Llama3.2-3B | P1 | -0.141 [-0.165, -0.116], 0.000 | -0.153 [-0.176, -0.131], 0.000 | -0.013 [-0.031, +0.006], 0.144 |
| gabungan1000 | Llama3.2-3B | P2 | -0.122 [-0.143, -0.101], 0.000 | -0.121 [-0.143, -0.099], 0.000 | +0.001 [-0.009, +0.012], 0.362 |
| gabungan1000 | Qwen3-4B | P1 | +0.043 [+0.024, +0.062], 0.001 | -0.001 [-0.013, +0.011], 0.678 | -0.044 [-0.062, -0.027], 0.000 |
| gabungan1000 | Qwen3-4B | P2 | +0.062 [+0.040, +0.085], 0.000 | +0.005 [-0.008, +0.019], 0.557 | -0.057 [-0.078, -0.038], 0.000 |

## Cochran's Q

         set           m parafrasa        Q      p
      uji400   Gemma3-4B        P1   1.4444 0.4857
      uji400   Gemma3-4B        P2   3.3750 0.1850
      uji400   Gemma3-4B        P3   1.7778 0.4111
      uji400 Llama3.1-8B        P1   6.8205 0.0330
      uji400 Llama3.1-8B        P2  21.2059 0.0000
      uji400 Llama3.1-8B        P3   2.2273 0.3284
      uji400 Llama3.2-3B        P1  85.3043 0.0000
      uji400 Llama3.2-3B        P2 105.9200 0.0000
      uji400 Llama3.2-3B        P3  18.6977 0.0001
      uji400    Qwen3-4B        P1  11.0000 0.0041
      uji400    Qwen3-4B        P2  10.8276 0.0045
      uji400    Qwen3-4B        P3   1.3000 0.5220
     baru600   Gemma3-4B        P1   3.6923 0.1578
     baru600   Gemma3-4B        P2   0.4516 0.7979
     baru600 Llama3.1-8B        P1   3.2500 0.1969
     baru600 Llama3.1-8B        P2  20.5946 0.0000
     baru600 Llama3.2-3B        P1 106.5714 0.0000
     baru600 Llama3.2-3B        P2 158.3361 0.0000
     baru600    Qwen3-4B        P1  15.5000 0.0004
     baru600    Qwen3-4B        P2  28.5652 0.0000
gabungan1000   Gemma3-4B        P1   4.9545 0.0840
gabungan1000   Gemma3-4B        P2   2.2128 0.3308
gabungan1000 Llama3.1-8B        P1   9.2421 0.0098
gabungan1000 Llama3.1-8B        P2  41.1061 0.0000
gabungan1000 Llama3.2-3B        P1 191.7875 0.0000
gabungan1000 Llama3.2-3B        P2 264.1959 0.0000
gabungan1000    Qwen3-4B        P1  26.3103 0.0000
gabungan1000    Qwen3-4B        P2  38.8267 0.0000

## P3 (urutan label dibalik) dibanding P1

          m kondisi  delta_macro_f1_P3_min_P1  ik_bawah  ik_atas  b  c  p_mcnemar  prediksi_positive_P1  prediksi_positive_P3  p_holm
   Qwen3-4B      ID                   -0.0338   -0.0595  -0.0110  2 12     0.0129                   171                   179  0.0259
   Qwen3-4B      EN                   -0.0122   -0.0367   0.0113  3  6     0.5078                   184                   186  0.5078
   Qwen3-4B    CAMP                   -0.0509   -0.0807  -0.0245  2 15     0.0023                   169                   183  0.0070
  Gemma3-4B      ID                    0.0206   -0.0063   0.0490 12  8     0.5034                   160                   145  1.0000
  Gemma3-4B      EN                    0.0163   -0.0094   0.0430 11  8     0.6476                   159                   144  1.0000
  Gemma3-4B    CAMP                    0.0213   -0.0091   0.0535 15 12     0.7011                   166                   141  1.0000
Llama3.2-3B      ID                    0.2086    0.1761   0.2385 61 16     0.0000                     2                    64  0.0000
Llama3.2-3B      EN                    0.0197   -0.0319   0.0710 41 37     0.7343                     4                    43  0.7343
Llama3.2-3B    CAMP                    0.0804    0.0263   0.1332 59 39     0.0544                     4                    59  0.1088
Llama3.1-8B      ID                   -0.0061   -0.0303   0.0168  9  7     0.8036                   145                   160  0.8036
Llama3.1-8B      EN                   -0.0307   -0.0554  -0.0080  4 14     0.0309                   124                   129  0.0927
Llama3.1-8B    CAMP                   -0.0139   -0.0324   0.0037  2  8     0.1094                   148                   140  0.2188

## Interaksi bahasa x model (GEE)

parafrasa  wald_chi2  df  p_wald               term    ROR  ik_bawah  ik_atas      p
       P1    48.7569   6  0.0000 Llama3.1-8B x CAMP 1.3680    1.1024   1.6976 0.0044
       P1    48.7569   6  0.0000 Llama3.2-3B x CAMP 1.9010    1.5252   2.3694 0.0000
       P1    48.7569   6  0.0000    Qwen3-4B x CAMP 1.0648    0.8634   1.3132 0.5573
       P1    48.7569   6  0.0000   Llama3.1-8B x EN 1.1585    0.8965   1.4970 0.2606
       P1    48.7569   6  0.0000   Llama3.2-3B x EN 1.6454    1.3137   2.0608 0.0000
       P1    48.7569   6  0.0000      Qwen3-4B x EN 0.7848    0.6314   0.9754 0.0289
       P2    74.3392   6  0.0000 Llama3.1-8B x CAMP 1.4297    1.1376   1.7968 0.0022
       P2    74.3392   6  0.0000 Llama3.2-3B x CAMP 2.0732    1.6606   2.5883 0.0000
       P2    74.3392   6  0.0000    Qwen3-4B x CAMP 1.0475    0.8396   1.3069 0.6809
       P2    74.3392   6  0.0000   Llama3.1-8B x EN 0.8822    0.6874   1.1322 0.3249
       P2    74.3392   6  0.0000   Llama3.2-3B x EN 2.1681    1.7400   2.7015 0.0000
       P2    74.3392   6  0.0000      Qwen3-4B x EN 0.8827    0.7007   1.1120 0.2895
       P3    24.5724   6  0.0004 Llama3.1-8B x CAMP 1.1997    0.9397   1.5318 0.1441
       P3    24.5724   6  0.0004 Llama3.2-3B x CAMP 1.5076    1.1896   1.9106 0.0007
       P3    24.5724   6  0.0004    Qwen3-4B x CAMP 1.0335    0.8292   1.2883 0.7691
       P3    24.5724   6  0.0004   Llama3.1-8B x EN 0.9479    0.7306   1.2299 0.6873
       P3    24.5724   6  0.0004   Llama3.2-3B x EN 1.1052    0.8665   1.4097 0.4204
       P3    24.5724   6  0.0004      Qwen3-4B x EN 0.9291    0.7443   1.1599 0.5160

## Determinisme

          m     n  identik_pct
  Gemma3-4B 150.0        100.0
Llama3.1-8B 150.0        100.0
Llama3.2-3B 150.0         98.7
   Qwen3-4B 150.0         99.3

## Llama 3.2: jawaban tidak valid di prompt ID

parafrasa  jumlah_invalid isi_invalid                                invalid_per_label  macro_f1_jika_n_neutral
       P1             141           n   {'positive': 93, 'neutral': 45, 'negative': 3}                    0.379
       P2             201           n {'positive': 115, 'neutral': 69, 'negative': 17}                    0.423
       P3             153           n  {'positive': 77, 'neutral': 57, 'negative': 19}                    0.614

## Angka lain

                                                 butir      nilai
jumlah panggilan total (semua file, tanpa baris dobel) 29400.0000
                           total waktu inferensi (jam)    14.8500
   rata-rata detik per panggilan, Gemma3-4B, uji P1+P2     2.5400
 rata-rata detik per panggilan, Llama3.1-8B, uji P1+P2     2.0200
 rata-rata detik per panggilan, Llama3.2-3B, uji P1+P2     1.5500
    rata-rata detik per panggilan, Qwen3-4B, uji P1+P2     0.6000
                      panjang teks uji: rata-rata kata    23.2000
                       panjang teks uji: maksimum kata    71.0000
                 panjang teks 600 baru: rata-rata kata    23.0000
                  panjang teks 600 baru: maksimum kata    77.0000
      baseline kelas mayoritas (negative), akurasi uji     0.3825
     baseline kelas mayoritas (negative), macro-F1 uji     0.1840

## CAMP dibanding kondisi terbaik

         set           m parafrasa terbaik  selisih_terbaik_min_CAMP  ik_bawah  ik_atas  p_holm
      uji400   Gemma3-4B        P1      EN                     0.016    -0.002    0.037   0.867
      uji400   Gemma3-4B        P2      ID                     0.007    -0.014    0.027   1.000
      uji400   Gemma3-4B        P3      EN                     0.011    -0.004    0.028   0.867
      uji400 Llama3.1-8B        P1    CAMP                     0.000       NaN      NaN     NaN
      uji400 Llama3.1-8B        P2    CAMP                     0.000       NaN      NaN     NaN
      uji400 Llama3.1-8B        P3    CAMP                     0.000       NaN      NaN     NaN
      uji400 Llama3.2-3B        P1    CAMP                     0.000       NaN      NaN     NaN
      uji400 Llama3.2-3B        P2      EN                     0.002    -0.010    0.015   0.727
      uji400 Llama3.2-3B        P3    CAMP                     0.000       NaN      NaN     NaN
      uji400    Qwen3-4B        P1      ID                     0.000    -0.022    0.022   1.000
      uji400    Qwen3-4B        P2      ID                     0.003    -0.020    0.026   1.000
      uji400    Qwen3-4B        P3      ID                     0.017    -0.008    0.044   1.000
     baru600   Gemma3-4B        P1      EN                     0.020     0.001    0.041   0.289
     baru600   Gemma3-4B        P2      EN                     0.004    -0.015    0.023   1.000
     baru600 Llama3.1-8B        P1      EN                     0.006    -0.015    0.027   1.000
     baru600 Llama3.1-8B        P2    CAMP                     0.000       NaN      NaN     NaN
     baru600 Llama3.2-3B        P1    CAMP                     0.000       NaN      NaN     NaN
     baru600 Llama3.2-3B        P2      EN                     0.001    -0.014    0.016   0.523
     baru600    Qwen3-4B        P1    CAMP                     0.000       NaN      NaN     NaN
     baru600    Qwen3-4B        P2      ID                     0.007    -0.010    0.024   0.581
gabungan1000   Gemma3-4B        P1      EN                     0.019     0.005    0.033   0.087
gabungan1000   Gemma3-4B        P2      ID                     0.003    -0.011    0.016   0.729
gabungan1000 Llama3.1-8B        P1      EN                     0.003    -0.014    0.021   0.603
gabungan1000 Llama3.1-8B        P2    CAMP                     0.000       NaN      NaN     NaN
gabungan1000 Llama3.2-3B        P1    CAMP                     0.000       NaN      NaN     NaN
gabungan1000 Llama3.2-3B        P2      EN                     0.001    -0.009    0.012   0.362
gabungan1000    Qwen3-4B        P1    CAMP                     0.000       NaN      NaN     NaN
gabungan1000    Qwen3-4B        P2      ID                     0.005    -0.008    0.019   0.557

## Bentuk keluaran mentah

          m   bentuk  jumlah
  Gemma3-4B negative    3140
  Gemma3-4B  neutral    1255
  Gemma3-4B positive    2955
Llama3.1-8B  negatif       8
Llama3.1-8B negative    3324
Llama3.1-8B  neutral    1489
Llama3.1-8B  positif     361
Llama3.1-8B positive    2164
Llama3.1-8B     suka       4
Llama3.2-3B        n    1033
Llama3.2-3B negative    4652
Llama3.2-3B  neutral    1454
Llama3.2-3B positive     211
   Qwen3-4B negative    2981
   Qwen3-4B  neutral    1031
   Qwen3-4B positive    3338

## Llama 3.2: jawaban n (ID) vs neutral (EN)

parafrasa  jawaban_n_ID  neutral_di_EN  irisan
       P1           141            122      89
       P2           201            182     149
       P3           153             18      16

## Macro-F1, 600 teks baru (train + valid)

          m parafrasa kondisi  macro_f1  ik_bawah  ik_atas  akurasi  tidak_valid
  Gemma3-4B        P1    CAMP     0.806     0.771    0.839    0.843            0
  Gemma3-4B        P1      EN     0.827     0.793    0.859    0.857            0
  Gemma3-4B        P1      ID     0.812     0.777    0.845    0.850            0
  Gemma3-4B        P2    CAMP     0.826     0.793    0.857    0.855            0
  Gemma3-4B        P2      EN     0.830     0.797    0.861    0.857            0
  Gemma3-4B        P2      ID     0.826     0.792    0.858    0.860            0
Llama3.1-8B        P1    CAMP     0.845     0.812    0.875    0.870            0
Llama3.1-8B        P1      EN     0.851     0.820    0.880    0.868            0
Llama3.1-8B        P1      ID     0.817     0.782    0.850    0.853            1
Llama3.1-8B        P2    CAMP     0.858     0.826    0.886    0.875            1
Llama3.1-8B        P2      EN     0.802     0.769    0.834    0.810            1
Llama3.1-8B        P2      ID     0.824     0.790    0.856    0.845            1
Llama3.2-3B        P1    CAMP     0.397     0.363    0.431    0.502            0
Llama3.2-3B        P1      EN     0.389     0.355    0.424    0.493            0
Llama3.2-3B        P1      ID     0.254     0.236    0.272    0.382          207
Llama3.2-3B        P2    CAMP     0.386     0.358    0.414    0.502            0
Llama3.2-3B        P2      EN     0.387     0.360    0.413    0.495            0
Llama3.2-3B        P2      ID     0.266     0.249    0.283    0.337          311
   Qwen3-4B        P1    CAMP     0.841     0.808    0.872    0.870            0
   Qwen3-4B        P1      EN     0.796     0.759    0.830    0.840            0
   Qwen3-4B        P1      ID     0.839     0.806    0.870    0.865            0
   Qwen3-4B        P2    CAMP     0.834     0.801    0.866    0.863            0
   Qwen3-4B        P2      EN     0.771     0.733    0.807    0.823            0
   Qwen3-4B        P2      ID     0.841     0.808    0.872    0.868            0

## Macro-F1, 1.000 teks (400 uji + 600 baru)

          m parafrasa kondisi  macro_f1  ik_bawah  ik_atas  akurasi  tidak_valid
  Gemma3-4B        P1    CAMP     0.813     0.787    0.839    0.849            0
  Gemma3-4B        P1      EN     0.832     0.807    0.856    0.861            0
  Gemma3-4B        P1      ID     0.821     0.794    0.846    0.856            0
  Gemma3-4B        P2    CAMP     0.834     0.809    0.858    0.861            0
  Gemma3-4B        P2      EN     0.832     0.807    0.856    0.859            0
  Gemma3-4B        P2      ID     0.837     0.811    0.861    0.867            0
Llama3.1-8B        P1    CAMP     0.843     0.818    0.867    0.867            0
Llama3.1-8B        P1      EN     0.846     0.822    0.869    0.862            0
Llama3.1-8B        P1      ID     0.811     0.783    0.836    0.844            1
Llama3.1-8B        P2    CAMP     0.853     0.829    0.875    0.871            1
Llama3.1-8B        P2      EN     0.791     0.765    0.816    0.801            1
Llama3.1-8B        P2      ID     0.819     0.793    0.843    0.838            1
Llama3.2-3B        P1    CAMP     0.407     0.381    0.432    0.510            0
Llama3.2-3B        P1      EN     0.394     0.367    0.420    0.499            0
Llama3.2-3B        P1      ID     0.253     0.240    0.266    0.381          348
Llama3.2-3B        P2    CAMP     0.388     0.367    0.409    0.503            0
Llama3.2-3B        P2      EN     0.389     0.369    0.409    0.497            0
Llama3.2-3B        P2      ID     0.267     0.254    0.279    0.340          512
   Qwen3-4B        P1    CAMP     0.842     0.816    0.866    0.869            0
   Qwen3-4B        P1      EN     0.798     0.770    0.825    0.840            0
   Qwen3-4B        P1      ID     0.841     0.815    0.865    0.866            0
   Qwen3-4B        P2    CAMP     0.837     0.811    0.861    0.864            0
   Qwen3-4B        P2      EN     0.780     0.751    0.808    0.828            0
   Qwen3-4B        P2      ID     0.842     0.817    0.866    0.868            0
