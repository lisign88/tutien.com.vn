// Cành Frontend: Menu Động Phủ (Tu Luyện, Luyện Đan, Luyện Võ, Luyện Khí)
(() => {
  let autoTimer = null;
  let activeSubTab = "tu_luyen";
  let activeDanGroup = "all";
  let activeVoType = "all";
  let activeVoRole = "all";
  let lastBanner = "Hãy nhấn vào Linh Cầu để bắt đầu hấp thu thiên địa linh khí.";
  let lastCraftResult = "";
  let mountContainer = null;
  let cachedAlchemy = null;
  let cachedMartial = null;
  let isActionBusy = false;

  function stopAuto() {
    if (autoTimer) {
      clearInterval(autoTimer);
      autoTimer = null;
    }
    const btn = document.getElementById("dpBtnAuto");
    if (btn) btn.textContent = "⏱️ Tự Động Tu Luyện: TẮT";
  }

  function updateTuLuyenControls(p) {
    if (!p || activeSubTab !== "tu_luyen") return;
    const stageInfo = document.getElementById("dpStageInfo");
    if (stageInfo) {
      let extraNote = "";
      if (p.realm_index === 0) {
        extraNote = p.allowed_max_stage === 10
          ? "Tư chất của bạn đủ sức chạm <b>Tầng 10 Cực Cảnh</b> của Luyện Thể!"
          : "Luyện Thể đạt Tầng 9 sẽ đột phá thẳng lên Trúc Cơ (Tầng 10 Cực Cảnh yêu cầu tư chất Thượng trở lên).";
      } else if (p.realm_index === 1) {
        extraNote = `Trần Trúc Cơ của bạn theo Tư Chất: <b>Tầng ${p.allowed_max_stage}</b> (Tầng Trúc Cơ đạt được sẽ quyết định trần Kim Đan sau này!).`;
      } else if (p.realm_index === 2) {
        extraNote = `Trần Kim Đan của bạn: <b>Tầng ${p.allowed_max_stage}</b> (dựa trên Tư Chất & đỉnh Trúc Cơ Tầng ${p.truc_co_peak || 9}).`;
      } else {
        extraNote = `Cảnh giới hiện tại: <b>${p.realm_display}</b> (4 giai đoạn: Sơ → Trung → Thượng → Viên Mãn).`;
      }
      stageInfo.innerHTML = extraNote;
    }

    const btnStage = document.getElementById("dpBtnBreakStage");
    const btnMajor = document.getElementById("dpBtnBreakMajor");
    const hint = document.getElementById("dpBreakHint");
    if (!btnStage || !btnMajor || !hint) return;

    if (p.can_breakthrough) {
      const bonusTxt = p.breakthrough_bonus > 0 ? ` (đã +${p.breakthrough_bonus}% từ Đan Dược)` : "";
      hint.textContent = `⚡ Tu Vi đã viên mãn! Tỉ lệ đột phá: ${p.breakthrough_rate}%${bonusTxt}`;

      if (p.next_stage_label) {
        btnStage.textContent = `⚡ Đột Phá → ${p.next_stage_label}`;
        btnStage.classList.remove("hidden");
      } else {
        btnStage.classList.add("hidden");
      }

      if (!p.next_stage_label && p.next_major_label) {
        btnMajor.textContent = `🌩️ Độ Kiếp Lên → ${p.next_major_label}`;
        btnMajor.classList.remove("hidden");
      } else if (p.can_advance_major_early && p.next_major_label) {
        btnMajor.textContent = `🌩️ Bỏ Qua Cực Cảnh → Lên ${p.next_major_label}`;
        btnMajor.classList.remove("hidden");
      } else {
        btnMajor.classList.add("hidden");
      }
    } else {
      btnStage.classList.add("hidden");
      btnMajor.classList.add("hidden");
      hint.textContent = p.breakthrough_bonus > 0 ? `Đan dược đang tích trữ: +${p.breakthrough_bonus}% tỉ lệ đột phá.` : "";
    }
  }

  async function doCultivate() {
    if (isActionBusy) return;
    isActionBusy = true;
    const orb = document.getElementById("dpQiOrb");
    if (orb) {
      orb.classList.add("pulse");
      setTimeout(() => orb.classList.remove("pulse"), 180);
    }
    try {
      const data = await window.GameAPI.request("/dong-phu/cultivate", { method: "POST" });
      lastBanner = data.result.message;
      const banner = document.getElementById("dpEventBanner");
      if (banner) banner.textContent = lastBanner;
      window.GameCore.updatePlayer(data.player);
      window.GameCore.prependLog("tu_luyen", data.result.message);
      if (data.result.event === "ky_ngo") window.GameCore.showToast("✨ Kỳ ngộ đốn ngộ!");
      if (data.player.can_breakthrough && autoTimer) {
        stopAuto();
        window.GameCore.showToast("⚡ Tu Vi đã viên mãn! Sẵn sàng Đột Phá!");
      }
    } catch (err) {
      window.GameCore.showToast(err.message);
      stopAuto();
    } finally {
      isActionBusy = false;
    }
  }

  async function doBreakthrough(advanceMajor) {
    if (isActionBusy) return;
    isActionBusy = true;
    try {
      const data = await window.GameAPI.request("/dong-phu/breakthrough", {
        method: "POST",
        body: JSON.stringify({ advance_major: advanceMajor }),
      });
      lastBanner = data.result.message;
      const banner = document.getElementById("dpEventBanner");
      if (banner) banner.textContent = lastBanner;
      window.GameCore.updatePlayer(data.player);
      window.GameCore.prependLog("dot_pha", data.result.message);
      window.GameCore.showToast(
        data.result.success ? `🎉 Đột phá thành công: ${data.result.new_realm}!` : "💥 Đột phá thất bại!"
      );
    } catch (err) {
      window.GameCore.showToast(err.message);
    } finally {
      isActionBusy = false;
    }
  }

  async function renderSubContent(bodyEl, player) {
    if (activeSubTab === "tu_luyen") {
      bodyEl.innerHTML = `
        <div class="cultivation-stage">
          <div id="dpQiOrb" class="qi-orb">
            <div class="qi-ring"></div>
            <div class="qi-core">
              <span>Tu Luyện</span>
              <small>Nhấn để thổ nạp</small>
            </div>
          </div>

          <div id="dpStageInfo" class="dp-stage-info"></div>

          <div class="cultivate-controls">
            <button id="dpBtnCultivate" class="btn btn-jade">🌿 Hấp Thu Linh Khí</button>
            <button id="dpBtnAuto" class="btn btn-ghost">⏱️ Tự Động Tu Luyện: ${autoTimer ? "BẬT" : "TẮT"}</button>
            <button id="dpBtnMeditate" class="btn btn-ghost">🧘 Điều Tức (Hồi HP & TL)</button>
            <button id="dpBtnBreakStage" class="btn btn-purple hidden"></button>
            <button id="dpBtnBreakMajor" class="btn btn-gold hidden"></button>
          </div>

          <div id="dpBreakHint" class="breakthrough-hint"></div>
          <div id="dpEventBanner" class="event-banner">${lastBanner}</div>
        </div>
      `;
      document.getElementById("dpQiOrb").onclick = doCultivate;
      document.getElementById("dpBtnCultivate").onclick = doCultivate;
      document.getElementById("dpBtnAuto").onclick = () => {
        if (autoTimer) {
          stopAuto();
        } else {
          autoTimer = setInterval(doCultivate, 2000);
          document.getElementById("dpBtnAuto").textContent = "⏱️ Tự Động Tu Luyện: BẬT";
          doCultivate();
        }
      };
      document.getElementById("dpBtnMeditate").onclick = () => window.GameCore.doQuickMeditate();
      document.getElementById("dpBtnBreakStage").onclick = () => doBreakthrough(false);
      document.getElementById("dpBtnBreakMajor").onclick = () => doBreakthrough(true);
      updateTuLuyenControls(player);
      return;
    }

    if (activeSubTab === "luyen_dan") {
      const alch = cachedAlchemy || (await window.GameAPI.request("/dong-phu/luyen-dan/status"));
      cachedAlchemy = alch;
      const furnaceHtml = alch.furnace
        ? `<b class="text-gold">${alch.furnace.name}</b> (${alch.furnace.rarity})<br/>
           <small class="muted" style="margin:0">+${alch.furnace.rate_bonus}% thành đan · +${alch.furnace.quality_bonus}% phẩm chất · +${alch.furnace.thunder_resist}% kháng Đan Lôi</small>`
        : `<span style="color:#ff8a80"><b>Chưa trang bị Lò Luyện Đan!</b></span><br/>
           <small class="muted" style="margin:0">Hãy mua Lò ở Vạn Bảo Các hoặc tự rèn ở Luyện Khí, rồi Trang Bị trong Túi Càn Khôn.</small>`;

      const prog = alch.progress;
      const promoteHtml = alch.next_rank_name
        ? `<div>Tiến độ lên <b>${alch.next_rank_name}</b>:</div>
           <div>• Thuần thục bậc hiện tại: <b>${prog.best_cur_prof}% / 90%</b> (Tỉ lệ: <b>${prog.best_cur_rate}%</b> &gt; 80%)</div>
           <div>• Luyện thành công đan bậc trên: <b>${prog.next_tier_successes} / 3 lần</b></div>
           ${
             prog.can_promote
               ? `<button id="dpBtnPromoteAlch" class="btn btn-gold btn-sm" style="margin-top:8px;">🏆 Thăng Cấp → ${alch.next_rank_name}</button>`
               : ""
           }`
        : `<div class="text-gold">Đã đạt đỉnh phong <b>Đan Đế</b>!</div>`;

      const groups = [{ key: "all", label: "Tất Cả" }, ...(alch.groups || [])];
      const filteredRecipes =
        activeDanGroup === "all"
          ? alch.recipes
          : alch.recipes.filter((r) => r.group === activeDanGroup);

      bodyEl.innerHTML = `
        <h3>🔥 Đan Phòng — Luyện Đan</h3>
        <p class="muted">7 cấp (Phụ Trợ → Đan Đế, mỗi cấp 9 Tinh) · 7 nhóm tác dụng · 6 Phẩm Chất · Đan bậc Đại Sư+ phẩm chất cao có Đan Lôi Kiếp!</p>

        <div class="dan-status-box">
          <div class="dan-info-card">
            <h4>🎖️ Cấp Luyện Đan: <span class="text-gold">${alch.title}</span></h4>
            ${promoteHtml}
          </div>
          <div class="dan-info-card">
            <h4>🔥 Lò Luyện Đan Đang Dùng</h4>
            ${furnaceHtml}
          </div>
        </div>

        <div class="dp-subtabs" style="margin-bottom:12px;">
          ${groups
            .map(
              (g) =>
                `<button class="dp-subtab dp-dan-filter ${activeDanGroup === g.key ? "active" : ""}" data-group="${g.key}">${g.label}</button>`
            )
            .join("")}
        </div>

        <div id="dpCraftResult" class="dp-result-bar ${lastCraftResult ? "" : "hidden"}" style="margin-top:0;margin-bottom:14px;">${lastCraftResult}</div>

        <div class="card-grid">
          ${filteredRecipes
            .map((r) => {
              const matsHtml = r.materials
                .map(
                  (m) =>
                    `<span class="dan-mat-chip ${m.have >= m.need ? "dan-mat-ok" : "dan-mat-miss"}">${m.name}: ${m.have}/${m.need}</span>`
                )
                .join("");
              const canClick = r.unlocked && alch.furnace && r.has_all_mats;
              let btnLabel = "🔥 Khai Lò Luyện";
              if (!alch.furnace) btnLabel = "Cần Lò Luyện";
              else if (!r.unlocked) btnLabel = "Chưa Mở Khóa";
              else if (!r.has_all_mats) btnLabel = "Thiếu Nguyên Liệu";

              return `
              <div class="item-card ${r.unlocked ? "" : "dan-locked"}">
                <div>
                  <div class="item-top">
                    <span class="item-title">${r.name}</span>
                    <span class="rarity">${r.tier_name}</span>
                  </div>
                  <div style="font-size:11.5px;color:var(--jade);margin-bottom:4px;">${r.group_label}</div>
                  <p class="item-desc">${r.desc}</p>
                  <div class="dp-meta-row" style="margin-top:6px;">
                    <span>🏔️ ${r.realm_label}</span>
                    <span>⚡ ${r.cost_stamina} TL</span>
                    <span class="dp-rate">🎯 ${r.success_rate}%</span>
                    ${r.has_thunder_tribulation ? `<span style="color:#c084fc">⚡ Có Lôi Kiếp</span>` : ""}
                  </div>
                  <div class="dan-mat-list">${matsHtml}</div>
                  <div style="font-size:11.5px;color:var(--muted);margin-top:6px;">
                    Thuần thục: <b>${r.proficiency}%</b> · Thành công: <b>${r.success_count}</b>
                  </div>
                  <div class="dan-prof-bar"><div class="dan-prof-fill" style="width:${r.proficiency}%"></div></div>
                  ${r.lock_reason ? `<div style="font-size:11.5px;color:#ff8a80;margin-top:5px;">🔒 ${r.lock_reason}</div>` : ""}
                </div>
                <div class="item-footer" style="margin-top:6px;">
                  <small class="muted" style="margin:0">${r.unlocked ? "Luyện để tăng thuần thục" : "Khóa"}</small>
                  <button class="btn btn-gold btn-sm dp-craft-dan" data-code="${r.code}" ${canClick ? "" : "disabled"}>${btnLabel}</button>
                </div>
              </div>`;
            })
            .join("")}
        </div>
      `;

      bodyEl.querySelectorAll(".dp-dan-filter").forEach((b) => {
        b.onclick = async () => {
          activeDanGroup = b.dataset.group;
          await renderSubContent(bodyEl, window.GameCore.getPlayer());
        };
      });

      const promoBtn = document.getElementById("dpBtnPromoteAlch");
      if (promoBtn) {
        promoBtn.onclick = async () => {
          if (isActionBusy) return;
          isActionBusy = true;
          try {
            const res = await window.GameAPI.request("/dong-phu/luyen-dan/promote", { method: "POST" });
            lastCraftResult = res.result.message;
            cachedAlchemy = res.alchemy;
            window.GameCore.updatePlayer(res.player);
            window.GameCore.prependLog("dot_pha", res.result.message);
            window.GameCore.showToast(`🏆 Thăng cấp: ${res.result.new_title}!`);
            await renderSubContent(bodyEl, res.player);
          } catch (err) {
            window.GameCore.showToast(err.message);
          } finally {
            isActionBusy = false;
          }
        };
      }

      bodyEl.querySelectorAll(".dp-craft-dan").forEach((b) => {
        b.onclick = async () => {
          if (isActionBusy) return;
          isActionBusy = true;
          b.disabled = true;
          try {
            const res = await window.GameAPI.request("/dong-phu/luyen-dan/craft", {
              method: "POST",
              body: JSON.stringify({ code: b.dataset.code }),
            });
            lastCraftResult = res.result.message;
            cachedAlchemy = res.alchemy;
            window.GameCore.updatePlayer(res.player);
            window.GameCore.prependLog("vat_pham", res.result.message);
            window.GameCore.showToast(res.result.success ? "🔥 Thành đan!" : "💨 Luyện thất bại (tăng thuần thục)!");
            await renderSubContent(bodyEl, res.player);
          } catch (err) {
            window.GameCore.showToast(err.message);
            b.disabled = false;
          } finally {
            isActionBusy = false;
          }
        };
      });
      return;
    }

    if (activeSubTab === "luyen_vo") {
      const mStatus = cachedMartial || (await window.GameAPI.request("/dong-phu/luyen-vo/status"));
      cachedMartial = mStatus;
      const act = mStatus.active_summary || {};
      const typeFilters = [{ key: "all", label: "Tất Cả" }, ...(mStatus.types || [])];
      const roleFilters = [{ key: "all", label: "Mọi Tác Dụng" }, ...(mStatus.roles || [])];
      let list = activeVoType === "all" ? mStatus.skills : mStatus.skills.filter((s) => s.mtype === activeVoType);
      if (activeVoRole !== "all") {
        list = list.filter((s) => s.role === activeVoRole);
      }

      bodyEl.innerHTML = `
        <h3>🥋 Diễn Võ Trường — Luyện Võ</h3>
        <p class="muted">Có thể vận hành <b>2 Công Pháp cùng lúc</b> (kết hợp <b>Luyện Khí + Luyện Thể</b> để kích hoạt Cộng Hưởng Song Tu!), cùng Võ Học vô hạn tầng, Pháp Thuật (Kim Đan+) và Thần Thông.</p>

        <div class="dan-status-box">
          <div class="dan-info-card">
            <h4>⚡ Kỹ Năng Đang Vận Hành ${act.has_synergy ? `<span class="badge badge-ok" style="margin-left:6px;">✨ Song Tu Thể-Khí (+15% TV, +10% C/T)</span>` : ""}</h4>
            <div>📖 Công Pháp Luyện Khí: <b class="text-gold">${act.cong_phap_khi || "Chưa kích hoạt"}</b></div>
            <div>🛡️ Công Pháp Luyện Thể: <b class="text-gold">${act.cong_phap_the || "Chưa kích hoạt"}</b></div>
            <div>🥋 Võ Học: <b class="text-gold">${act.vo_hoc || "—"}</b></div>
            <div>🔮 Pháp Thuật: <b class="text-gold">${act.phap_thuat || "—"}</b></div>
            <div>⚡ Thần Thông: <b class="text-gold">${act.than_thong || "—"}</b> ${
              mStatus.than_thong_cd > 0 ? `<small style="color:#ff8a80">(Hồi ${mStatus.than_thong_cd} trận)</small>` : `<small style="color:var(--jade)">(Sẵn sàng)</small>`
            }</div>
          </div>
          <div class="dan-info-card">
            <h4>🌌 Ngộ Đạo & Truyền Thừa</h4>
            <p class="muted" style="margin-bottom:10px;">Tự Ngộ để lĩnh hội Công Pháp Song Tu / Tuyệt Học / Thần Thông, hoặc Thỉnh Giáo Trưởng Bối Tông Môn xin Truyền Thừa!</p>
            <div style="display:flex;flex-wrap:wrap;gap:8px;">
              <button id="dpBtnTuNgo" class="btn btn-purple btn-sm">🌌 Tự Ngộ (25 TL · 50 LT)</button>
              <button id="dpBtnTruongBoi" class="btn btn-gold btn-sm">🙏 Thỉnh Giáo Trưởng Bối (25 TL · 50 LT)</button>
            </div>
          </div>
        </div>

        <div class="dp-subtabs" style="margin-bottom:8px;padding-bottom:8px;">
          ${typeFilters
            .map(
              (t) =>
                `<button class="dp-subtab dp-vo-filter ${activeVoType === t.key ? "active" : ""}" data-type="${t.key}">${t.label}</button>`
            )
            .join("")}
        </div>
        <div class="dp-subtabs" style="margin-bottom:12px;">
          ${roleFilters
            .map(
              (r) =>
                `<button class="dp-subtab dp-vo-role ${activeVoRole === r.key ? "active" : ""}" data-role="${r.key}">${r.label}</button>`
            )
            .join("")}
        </div>

        <div id="dpCraftResult" class="dp-result-bar ${lastCraftResult ? "" : "hidden"}" style="margin-top:0;margin-bottom:14px;">${lastCraftResult}</div>

        <div class="card-grid">
          ${list
            .map((s) => {
              let actionHtml = "";
              if (s.is_learned) {
                actionHtml = `
                  <div style="display:flex;gap:6px;">
                    <button class="btn ${s.is_active ? "btn-ghost" : "btn-gold"} btn-sm dp-vo-act" data-code="${s.code}">${s.is_active ? "Đang Dùng" : "Kích Hoạt"}</button>
                    <button class="btn btn-jade btn-sm dp-vo-prac" data-code="${s.code}">Luyện (12 TL)</button>
                  </div>`;
              } else if (s.can_learn_direct) {
                const costTxt = s.learn_cost > 0 ? ` (${s.learn_cost.toLocaleString()} LT)` : " (Miễn phí)";
                actionHtml = `<button class="btn btn-gold btn-sm dp-vo-learn" data-code="${s.code}">Học${costTxt}</button>`;
              } else {
                actionHtml = `<span class="badge badge-muted">${s.req_realm_ok ? "Cần Ngộ / Đoạt / Tông Môn" : `Cần ${s.min_realm_name}+`}</span>`;
              }

              return `
              <div class="item-card ${s.is_active ? "equipped" : ""} ${!s.is_learned && !s.can_learn_direct ? "dan-locked" : ""}">
                <div>
                  <div class="item-top">
                    <span class="item-title" style="color:${s.quality_color}">${s.name}</span>
                    <span class="rarity">${s.quality_name}</span>
                  </div>
                  <div style="font-size:11.5px;color:var(--jade);margin-bottom:4px;">${s.mtype_label} · ${s.subtype}</div>
                  <p class="item-desc">${s.desc}</p>
                  <div class="dp-meta-row" style="margin-top:6px;">
                    <span>📌 ${s.source_label}</span>
                    <span>🏔️ ${s.min_realm_name}+</span>
                  </div>
                  ${
                    s.is_learned
                      ? `<div style="font-size:11.5px;color:var(--gold-soft);margin-top:6px;">Thuần thục: <b>${s.mastery_label}</b></div>
                         <div class="dan-prof-bar"><div class="dan-prof-fill" style="width:${Math.min(100, s.proficiency)}%"></div></div>`
                      : ""
                  }
                </div>
                <div class="item-footer" style="margin-top:8px;">
                  <small class="muted" style="margin:0">${s.is_learned ? "Đã lĩnh hội" : "Chưa học"}</small>
                  ${actionHtml}
                </div>
              </div>`;
            })
            .join("")}
        </div>
      `;

      bodyEl.querySelectorAll(".dp-vo-filter").forEach((b) => {
        b.onclick = async () => {
          activeVoType = b.dataset.type;
          await renderSubContent(bodyEl, window.GameCore.getPlayer());
        };
      });
      bodyEl.querySelectorAll(".dp-vo-role").forEach((b) => {
        b.onclick = async () => {
          activeVoRole = b.dataset.role;
          await renderSubContent(bodyEl, window.GameCore.getPlayer());
        };
      });

      const callVo = async (endpoint, code, btnEl) => {
        if (isActionBusy) return;
        isActionBusy = true;
        if (btnEl) btnEl.disabled = true;
        try {
          const res = await window.GameAPI.request(`/dong-phu/luyen-vo/${endpoint}`, {
            method: "POST",
            body: JSON.stringify({ code }),
          });
          lastCraftResult = res.result.message;
          cachedMartial = res.martial;
          window.GameCore.updatePlayer(res.player);
          window.GameCore.prependLog("tu_luyen", res.result.message);
          window.GameCore.showToast(res.result.message);
          await renderSubContent(bodyEl, res.player);
        } catch (err) {
          window.GameCore.showToast(err.message);
          if (btnEl) btnEl.disabled = false;
        } finally {
          isActionBusy = false;
        }
      };

      document.getElementById("dpBtnTuNgo").onclick = (e) => callVo("comprehend", "tu_ngo", e.currentTarget);
      document.getElementById("dpBtnTruongBoi").onclick = (e) => callVo("comprehend", "truong_boi", e.currentTarget);
      bodyEl.querySelectorAll(".dp-vo-learn").forEach((b) => { b.onclick = () => callVo("learn", b.dataset.code, b); });
      bodyEl.querySelectorAll(".dp-vo-act").forEach((b) => { b.onclick = () => callVo("activate", b.dataset.code, b); });
      bodyEl.querySelectorAll(".dp-vo-prac").forEach((b) => { b.onclick = () => callVo("practice", b.dataset.code, b); });
      return;
    }

    if (activeSubTab === "luyen_khi") {
      const data = await window.GameAPI.request("/dong-phu/luyen-khi/recipes");
      bodyEl.innerHTML = `
        <h3>⚒️ Khí Phòng — Luyện Khí</h3>
        <p class="muted">Dùng chân hỏa tự rèn Pháp Bảo tiết kiệm hơn mua sẵn. Nguyên tố <b>Kim / Hỏa / Lôi / Vô</b> tăng tỉ lệ thành công; có 20% xuất Khí Linh cộng hưởng tăng vĩnh viễn Công Kích!</p>
        <div class="card-grid">
          ${data.recipes
            .map(
              (r) => `
            <div class="item-card">
              <div>
                <div class="item-top">
                  <span class="item-title">${r.name}</span>
                  <span class="rarity">${r.rarity}</span>
                </div>
                <p class="item-desc">${r.desc}</p>
                <div class="dp-meta-row" style="margin-top:8px;">
                  <span>💎 ${r.cost_linh_thach.toLocaleString()}</span>
                  <span>⚡ ${r.cost_stamina} TL</span>
                  <span class="dp-rate">🎯 ${r.success_rate}%</span>
                </div>
              </div>
              <div class="item-footer">
                <small class="muted" style="margin:0">${r.min_realm_name}+</small>
                <button class="btn btn-purple btn-sm dp-forge-khi" data-code="${r.code}" ${r.unlocked ? "" : "disabled"}>
                  ${r.unlocked ? "Khai Lò Rèn" : "Chưa Đủ Cảnh Giới"}
                </button>
              </div>
            </div>`
            )
            .join("")}
        </div>
        <div id="dpCraftResult" class="dp-result-bar ${lastCraftResult ? "" : "hidden"}">${lastCraftResult}</div>
      `;
      bodyEl.querySelectorAll(".dp-forge-khi").forEach((b) => {
        b.onclick = async () => {
          try {
            const res = await window.GameAPI.request("/dong-phu/luyen-khi/forge", {
              method: "POST",
              body: JSON.stringify({ code: b.dataset.code }),
            });
            lastCraftResult = res.result.message;
            window.GameCore.updatePlayer(res.player);
            window.GameCore.showToast(res.result.success ? "⚒️ Rèn Pháp Bảo thành công!" : "💥 Rèn thất bại!");
            window.GameCore.refreshLogs();
            const bar = document.getElementById("dpCraftResult");
            if (bar) { bar.textContent = lastCraftResult; bar.classList.remove("hidden"); }
          } catch (err) {
            window.GameCore.showToast(err.message);
          }
        };
      });
      return;
    }

    if (activeSubTab === "tui_do") {
      if (window.MenuTuiDo && typeof window.MenuTuiDo.render === "function") {
        window.MenuTuiDo.render(bodyEl, player);
      }
    }
  }

  async function render(container, player) {
    mountContainer = container;
    container.innerHTML = `
      <div class="dp-subtabs">
        <button class="dp-subtab ${activeSubTab === "tu_luyen" ? "active" : ""}" data-sub="tu_luyen">✨ Tu Luyện</button>
        <button class="dp-subtab ${activeSubTab === "luyen_dan" ? "active" : ""}" data-sub="luyen_dan">🔥 Luyện Đan</button>
        <button class="dp-subtab ${activeSubTab === "luyen_vo" ? "active" : ""}" data-sub="luyen_vo">🥋 Luyện Võ</button>
        <button class="dp-subtab ${activeSubTab === "luyen_khi" ? "active" : ""}" data-sub="luyen_khi">⚒️ Luyện Khí</button>
        <button class="dp-subtab ${activeSubTab === "tui_do" ? "active" : ""}" data-sub="tui_do">🎒 Túi Càn Khôn</button>
      </div>
      <div id="dpSubBody"></div>
    `;

    container.querySelectorAll(".dp-subtab").forEach((btn) => {
      btn.onclick = async () => {
        if (activeSubTab === "tu_luyen") stopAuto();
        activeSubTab = btn.dataset.sub;
        lastCraftResult = "";
        cachedAlchemy = null;
        cachedMartial = null;
        await render(mountContainer, window.GameCore.getPlayer());
      };
    });

    await renderSubContent(document.getElementById("dpSubBody"), player);
  }

  function handlePlayerUpdate(p) {
    if (activeSubTab === "tu_luyen") {
      updateTuLuyenControls(p);
    } else if (activeSubTab === "tui_do") {
      const bodyEl = document.getElementById("dpSubBody");
      if (bodyEl && window.MenuTuiDo) window.MenuTuiDo.render(bodyEl, p);
    }
  }

  window.MenuDongPhu = {
    openSubTab: (sub) => { activeSubTab = sub; },
  };

  window.GameCore.registerMenu("dong_phu", {
    render,
    onPlayerUpdate: handlePlayerUpdate,
    onLeave: stopAuto,
  });
})();
