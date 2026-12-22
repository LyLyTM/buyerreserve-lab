# buyerreserve-lab — buyer-offering với reserve trong bilateral trade, chính xác quy mô nhỏ

Mô phỏng chính xác quy mô nhỏ cơ chế của **The Exact Welfare Guarantee
of Buyer-Offering with a Reserve in Bilateral Trade**
([arXiv:2612.34161](https://arxiv.org/abs/2612.34161), nộp 21/12/2026).
Chỉ đọc abstract nên đây là **tái dựng tường minh**, không phải tái lập
bài báo. Abstract công bố: giá cố định tốt nhất bảo đảm khoảng `0,738`
phúc lợi tối ưu; buyer đưa giá chấp nhận-hoặc-thôi không thấp hơn một
reserve do nhà thiết kế chọn bảo đảm đúng `ρ* = 0,80150...`, xấu nhất
gắn luật doanh thu bằng nhau phía người bán; người bán tối đa ba mức
chi phí bảo đảm `0,8496...`; reserve là hạn chế tốt nhất lên giá chào
của buyer (số liệu tác giả công bố, chưa tái lập).

## Mô hình tái dựng

- Chi phí người bán `c` theo phân phối hữu hạn `F` (nhà thiết kế biết).
  Giá trị buyer `v ≥ 0` nhà thiết kế **không** biết khi chọn reserve:
  reserve (có thể ngẫu nhiên hoá, công bố trước khi buyer chào giá)
  chỉ phụ thuộc `F`. Bảo đảm của một reserve là
  `inf_v W(v)/OPT(v)` — tỉ lệ của một phân phối buyer là trung bình
  có trọng số OPT của các tỉ lệ từng giá trị đơn, nên trường hợp xấu
  nhất là một giá trị đơn.
- Buyer chào `p ≥ r`, `p ≤ v`, tối đa `(v−p)·P(c≤p)`; người bán nhận
  khi `c ≤ p`. Phúc lợi `W = E[c] + E[(v−c)·1{giao dịch}]`,
  `OPT(v) = E[max(v,c)]`.
- `inf_v` tính **chính xác**: giữa các điểm gãy (điểm chi phí, `r`,
  giá trị buyer hoà tiện ích giữa hai mức chào) cả `W` lẫn `OPT` đều
  affine theo `v` nên tỉ lệ đơn điệu; xét cả giá trị đúng lẫn giới
  hạn trái tại điểm gãy — bỏ giới hạn trái sẽ thổi phồng bảo đảm.
- Reserve xác định/ngẫu nhiên hoá tối ưu trên lưới ứng viên khai báo
  (mặc định bước `1/20` trên `[0,1]` cộng điểm chi phí): bảo đảm báo
  cáo là cận dưới đạt được của sup thật. Bản ngẫu nhiên hoá là LP
  chính xác (simplex Bland, `Fraction`). Thư viện chuẩn thuần.

## Phát hiện chính (benchmark 8 bảng, ~78 giây)

- **Ngẫu nhiên hoá reserve là toàn bộ câu chuyện**: seller ba điểm xấu
  nhất trong census (`c=0` xác suất `3/5`, `1/2` xác suất `1/10`, `1`
  xác suất `3/10`) chỉ đạt `0,7538` với reserve xác định tốt nhất
  nhưng `0,8487` với reserve ngẫu nhiên hoá (lưới `1/20`), `0,8506`
  ở lưới `1/40` — ôm đúng mốc ba-chi-phí `0,8496...` của abstract từ
  hai phía theo độ mịn lưới. Khoảng cách ngẫu nhiên−xác định trung vị
  `0,050–0,063` trên các census 2/3/4 điểm, tối đa `0,112`.
- **Census**: hai điểm bảo đảm ngẫu nhiên min `0,8657`; ba điểm
  (180 seller) min `0,8434` ở lưới reserve `1/10`, trung vị `0,8956`;
  bốn điểm (84 seller cấu trúc + 227 tìm kiếm ngẫu nhiên có seed) min
  `0,8390`, tinh chỉnh lưới `1/20` thành `0,8452` — vẫn trên mốc tổng
  thể `0,80150...`, tức họ cực trị thật cần support giàu/liên tục hơn
  lưới census này, khớp vai trò luật doanh thu bằng nhau trong
  abstract. Họ equal-revenue rời rạc trên `[0,1]` (xác suất sống sót
  giảm nửa khi khoảng cách tới 1 giảm nửa) bảo đảm ngẫu nhiên
  `0,8615–0,8800`, xác định chỉ `0,7604–0,7778`.
- **Giá cố định hai mặt**: seller hai điểm giá cố định đạt đúng `1`
  (giá tại điểm chi phí thấp thu trọn gains), nhưng census ba điểm
  min `0,6667`, bốn điểm min `0,7000` — dưới cả mốc `0,738` của
  abstract vì census rời rạc hoá cả phía seller; trung vị vẫn cao
  (`0,9091` ba điểm). Không reserve: seller xấu nhất ba điểm `0,7400`,
  equal-revenue `0,7083–0,7500`.
- **Reserve xác định có vách**: trên seller xấu nhất, bảo đảm theo `r`
  đỉnh `0,7489` tại `r=0,1` rồi sụp đơn điệu (`0,6604` tại `0,3`,
  `0,3500` tại `1,0`) vì buyer giá trị vừa dưới `r` bị chặn hẳn —
  giới hạn trái tại `v=r` là ràng buộc chặt. Phân phối reserve tối ưu
  đặt `49,6%` tại `0`, `18,1%` tại `1`, phần còn lại rải `1/4–13/20`;
  tỉ lệ hỗn hợp theo `v` phẳng `0,853–0,876` trên `v=3/8..2`, chạm
  đáy ở giới hạn trái `v=1/4`.
- **Biết phân phối buyer đáng giá bao nhiêu**: reserve oracle biết
  phân phối buyer đạt `1,0000` cho buyer đơn giá trị, `0,9667–0,9909`
  cho hỗn hợp, so `0,8663–0,9664` của reserve chỉ-biết-seller — phần
  lớn khoảng cách tới 1 là giá của việc không biết phía buyer, không
  phải yếu kém của cơ chế.
- **Hạn chế giá chào tuỳ ý**: trên từng seller riêng, tập giá cho phép
  `{0}` (= giá cố định 0) đạt `0,9500` trên seller xấu nhất ba điểm,
  hơn cả reserve ngẫu nhiên hoá — tính tối ưu của reserve trong
  abstract là tính chất xấu-nhất-trên-seller, không phải từng seller.
  Tập cho phép đầy đủ lưới phần tư quay về đúng bảo đảm không-reserve
  `0,7400`.
- **Lệch mô hình seller**: reserve tối ưu cho `F` đem dùng khi seller
  thật lệch (dịch `0,1` khối lượng, dời điểm chi phí giữa, thêm atom)
  mất `0–0,056` bảo đảm; tệ nhất dịch khối lượng từ chi phí cao xuống
  thấp (`0,8487 → 0,7923`, tối ưu lại được `0,8505`). Reserve xác định
  lệch mô hình còn tệ hơn (`0,7042–0,7831`).

## Chạy

```bash
python3 -m unittest discover -s tests   # 18 test, ~6 giây
python3 -m benchmarks.bench             # 8 bảng, ~78 giây
```

## English summary

Exact small-scale lab for buyer-offering with a reserve in bilateral
trade (abstract-only reconstruction of arXiv:2612.34161). The reserve —
possibly randomised, announced before the buyer offers — depends only
on the seller's cost distribution; its guarantee is the infimum over
buyer values of welfare over optimal welfare, computed exactly at
critical values including left limits. Randomising the reserve is the
whole story: the worst three-point seller in census reaches only
0.7538 deterministically but 0.8487–0.8506 randomised, bracketing the
abstract's three-cost constant 0.8496...; four-point census minimum is
0.8390, still above the overall 0.80150..., so the true extremal
family needs richer support. Fixed price is perfect for two-point
sellers yet drops to 0.6667 in the three-point census. Knowing the
buyer distribution (oracle reserve) recovers most of the remaining
gap, and an arbitrary allowed-price set can beat the reserve on a
single seller — reserve optimality is a worst-case-over-sellers
property. Pure standard library, exact `Fraction` arithmetic, 18 tests.
