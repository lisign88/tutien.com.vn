// Cành Frontend: Menu Động Phủ (Tu Luyện, Luyện Đan, Luyện Võ, Luyện Khí)
(() => {
  let autoTimer = null;
  let activeSubTab = "tu_luyen";
  let activeDanGroup = "all";
  let danShowAll = false;
  let danSearch = "";
  let activeVoType = "all";
  let activeVoRole = "all";
  let voShowAll = false;
  let voSearch = "";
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

      const groups = [{ key: "all", label: "Tất Cả 7 Nhóm Đan" }, ...(alch.groups || [])];
      let filteredRecipes = alch.recipes.filter((r) => (danShowAll ? true : r.unlocked));
      if (activeDanGroup !== "all") filteredRecipes = filteredRecipes.filter((r) => r.group === activeDanGroup);
      if (danSearch.trim()) {
        const kw = danSearch.trim().toLowerCase();
        filteredRecipes = filteredRecipes.filter((r) => r.name.toLowerCase().includes(kw) || r.desc.toLowerCase().includes(kw));
      }

      const unlockedCount = alch.recipes.filter((r) => r.unlocked).length;

      bodyEl.innerHTML = `
        <div class="dan-status-box">
          <div class="dan-info-card">
            <h4>🎖️ Luyện Đan Sư: <span class="text-gold">${alch.title}</span></h4>
            ${promoteHtml}
          </div>
          <div class="dan-info-card">
            <h4>🔥 Lò Luyện Đan Đang Dùng</h4>
            ${furnaceHtml}
          </div>
        </div>

        <div class="smart-toolbar">
          <div class="seg-toggle">
            <button class="seg-btn dp-dan-scope ${!danShowAll ? "active" : ""}" data-all="0">✅ Đã Mở (${unlockedCount})</button>
            <button class="seg-btn dp-dan-scope ${danShowAll ? "active" : ""}" data-all="1">📚 Tất Cả (${alch.recipes.length})</button>
          </div>
          <div class="smart-toolbar-group">
            <select id="dpDanGroupSelect" class="smart-select">
              ${groups.map((g) => `<option value="${g.key}" ${activeDanGroup === g.key ? "selected" : ""}>${g.label}</option>`).join("")}
            </select>
            <input id="dpDanSearch" class="smart-search" type="text" placeholder="🔍 Tìm tên đan..." value="${danSearch}" />
          </div>
        </div>

        <div id="dpCraftResult" class="dp-result-bar ${lastCraftResult ? "" : "hidden"}" style="margin-top:0;margin-bottom:14px;">${lastCraftResult}</div>

        ${
          filteredRecipes.length === 0
            ? `<div class="tui-do-empty">Không tìm thấy đan phương phù hợp. Hãy chuyển sang tab <b>Tất Cả</b> hoặc đổi bộ lọc.</div>`
            : `<div class="card-grid">
          ${filteredRecipes
            .map((r) => {
              const matsHtml = r.materials
                .map(
                  (m) =>
                    `<span class="dan-mat-chip ${m.have >= m.need ? "dan-mat-ok" : "dan-mat-miss"}">${m.name}: ${m.have}/${m.need}</span>`
                )
                .join("");
              const canClick = r.unlocked && alch.furnace && r.has_all_mats;
              let btnLabel = "🔥 Khai Lò";
              if (!alch.furnace) btnLabel = "Cần Lò";
              else if (!r.unlocked) btnLabel = "Khóa";
              else if (!r.has_all_mats) btnLabel = "Thiếu Dược";

              return `
              <div class="item-card ${r.unlocked ? "" : "dan-locked"}">
                <div>
                  <div class="item-top">
                    <span class="item-title">${r.name}</span>
                    <span class="rarity">${r.tier_name}</span>
                  </div>
                  <div style="font-size:11.5px;color:var(--jade);margin-bottom:4px;">${r.group_label} · 🏔️ ${r.realm_label}</div>
                  <p class="item-desc">${r.desc}</p>
                  <div class="dp-meta-row" style="margin-top:6px;">
                    <span>⚡ ${r.cost_stamina} TL</span>
                    <span class="dp-rate">🎯 ${r.success_rate}%</span>
                    ${r.has_thunder_tribulation ? `<span style="color:#c084fc">⚡ Lôi Kiếp</span>` : ""}
                  </div>
                  <div class="dan-mat-list">${matsHtml}</div>
                  <div style="font-size:11.5px;color:var(--muted);margin-top:6px;">
                    Thuần thục: <b>${r.proficiency}%</b> · Thành công: <b>${r.success_count}</b>
                  </div>
                  <div class="dan-prof-bar"><div class="dan-prof-fill" style="width:${r.proficiency}%"></div></div>
                  ${r.lock_reason ? `<div style="font-size:11.5px;color:#ff8a80;margin-top:5px;">🔒 ${r.lock_reason}</div>` : ""}
                </div>
                <div class="item-footer" style="margin-top:4px;">
                  <small class="muted" style="margin:0">${r.unlocked ? "Sẵn sàng luyện" : "Chưa mở"}</small>
                  <button class="btn btn-gold btn-sm dp-craft-dan" data-code="${r.code}" ${canClick ? "" : "disabled"}>${btnLabel}</button>
                </div>
              </div>`;
            })
            .join("")}
        </div>`
        }
      `;

      bodyEl.querySelectorAll(".dp-dan-scope").forEach((b) => {
        b.onclick = async () => {
          danShowAll = b.dataset.all === "1";
          await renderSubContent(bodyEl, window.GameCore.getPlayer());
        };
      });
      document.getElementById("dpDanGroupSelect").onchange = async (e) => {
        activeDanGroup = e.target.value;
        await renderSubContent(bodyEl, window.GameCore.getPlayer());
      };
      document.getElementById("dpDanSearch").oninput = async (e) => {
        danSearch = e.target.value;
        const pos = e.target.selectionStart;
        await renderSubContent(bodyEl, window.GameCore.getPlayer());
        const inp = document.getElementById("dpDanSearch");
        if (inp) { inp.focus(); inp.setSelectionRange(pos, pos); }
      };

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
      const typeFilters = [{ key: "all", label: "Tất Cả Loại" }, ...(mStatus.types || [])];
      const roleFilters = [{ key: "all", label: "Mọi Tác Dụng" }, ...(mStatus.roles || [])];

      const actionableCount = mStatus.skills.filter((s) => s.is_learned || s.can_learn_direct).length;
      let list = mStatus.skills.filter((s) => (voShowAll ? true : s.is_learned || s.can_learn_direct));
      if (activeVoType !== "all") list = list.filter((s) => s.mtype === activeVoType);
      if (activeVoRole !== "all") list = list.filter((s) => s.role === activeVoRole);
      if (voSearch.trim()) {
        const kw = voSearch.trim().toLowerCase();
        list = list.filter((s) => s.name.toLowerCase().includes(kw) || s.desc.toLowerCase().includes(kw));
      }
      // Sắp xếp thông minh: Đang dùng lên đầu -> Đã học -> Có thể học -> Chưa mở
      list.sort((a, b) => (b.is_active - a.is_active) || (b.is_learned - a.is_learned) || (b.can_learn_direct - a.can_learn_direct));

      const slotPill = (label, val) => {
        const filled = val && val !== "Chưa kích hoạt";
        return `<div class="vo-slot-pill ${filled ? "filled" : ""}"><span>${label}</span><strong title="${val}">${val || "Trống"}</strong></div>`;
      };

      bodyEl.innerHTML = `
        <div class="vo-active-ribbon">
          ${slotPill("📖 Luyện Khí", act.cong_phap_khi)}
          ${slotPill("🛡️ Luyện Thể", act.cong_phap_the)}
          ${slotPill("🥋 Võ Học", act.vo_hoc)}
          ${slotPill("🔮 Pháp Thuật", act.phap_thuat)}
          ${slotPill(`⚡ Thần Thông ${mStatus.than_thong_cd > 0 ? `(Hồi ${mStatus.than_thong_cd})` : ""}`, act.than_thong)}
        </div>

        <div class="vo-action-bar">
          <div>
            ${act.has_synergy ? `<span class="badge badge-ok" style="margin-right:8px;">✨ Song Tu Thể-Khí (+15% TV, +10% C/T)</span>` : ""}
            <span style="color:var(--muted)">Tìm tuyệt học hiếm & Thần Thông qua Đốn Ngộ hoặc Trưởng Bối:</span>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button id="dpBtnTuNgo" class="btn btn-purple btn-sm">🌌 Tự Ngộ (25 TL · 50 LT)</button>
            <button id="dpBtnTruongBoi" class="btn btn-gold btn-sm">🙏 Thỉnh Giáo Trưởng Bối</button>
          </div>
        </div>

        <div class="smart-toolbar">
          <div class="seg-toggle">
            <button class="seg-btn dp-vo-scope ${!voShowAll ? "active" : ""}" data-all="0">✅ Của Tôi / Có Thể Học (${actionableCount})</button>
            <button class="seg-btn dp-vo-scope ${voShowAll ? "active" : ""}" data-all="1">📚 Toàn Bộ (${mStatus.skills.length})</button>
          </div>
          <div class="smart-toolbar-group">
            <select id="dpVoTypeSelect" class="smart-select">
              ${typeFilters.map((t) => `<option value="${t.key}" ${activeVoType === t.key ? "selected" : ""}>${t.label}</option>`).join("")}
            </select>
            <select id="dpVoRoleSelect" class="smart-select">
              ${roleFilters.map((r) => `<option value="${r.key}" ${activeVoRole === r.key ? "selected" : ""}>${r.label}</option>`).join("")}
            </select>
            <input id="dpVoSearch" class="smart-search" type="text" placeholder="🔍 Tìm bí kíp..." value="${voSearch}" />
          </div>
        </div>

        <div id="dpCraftResult" class="dp-result-bar ${lastCraftResult ? "" : "hidden"}" style="margin-top:0;margin-bottom:14px;">${lastCraftResult}</div>

        ${
          list.length === 0
            ? `<div class="tui-do-empty">Chưa có bí kíp nào khớp bộ lọc. Hãy chọn <b>Toàn Bộ (${mStatus.skills.length})</b> để xem thêm!</div>`
            : `<div class="card-grid">
          ${list
            .map((s) => {
              let actionHtml = "";
              if (s.is_learned) {
                actionHtml = `
                  <div style="display:flex;gap:6px;">
                    <button class="btn ${s.is_active ? "btn-ghost" : "btn-gold"} btn-sm dp-vo-act" data-code="${s.code}">${s.is_active ? "Đang Dùng" : "Kích Hoạt"}</button>
                    <button class="btn btn-jade btn-sm dp-vo-prac" data-code="${s.code}">Luyện</button>
                  </div>`;
              } else if (s.can_learn_direct) {
                const costTxt = s.learn_cost > 0 ? ` (${s.learn_cost.toLocaleString()} LT)` : " (Miễn phí)";
                actionHtml = `<button class="btn btn-gold btn-sm dp-vo-learn" data-code="${s.code}">Học${costTxt}</button>`;
              } else {
                actionHtml = `<span class="badge badge-muted">${s.req_realm_ok ? "Ngộ / Đoạt / Tông Môn" : `Cần ${s.min_realm_name}+`}</span>`;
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
                  </div>
                  ${
                    s.is_learned
                      ? `<div style="font-size:11.5px;color:var(--gold-soft);margin-top:6px;">Thuần thục: <b>${s.mastery_label}</b></div>
                         <div class="dan-prof-bar"><div class="dan-prof-fill" style="width:${Math.min(100, s.proficiency)}%"></div></div>`
                      : ""
                  }
                </div>
                <div class="item-footer" style="margin-top:6px;">
                  <small class="muted" style="margin:0">${s.is_learned ? "Đã học" : `🏔️ ${s.min_realm_name}+`}</small>
                  ${actionHtml}
                </div>
              </div>`;
            })
            .join("")}
        </div>`
        }
      `;

      bodyEl.querySelectorAll(".dp-vo-scope").forEach((b) => {
        b.onclick = async () => {
          voShowAll = b.dataset.all === "1";
          await renderSubContent(bodyEl, window.GameCore.getPlayer());
        };
      });
      document.getElementById("dpVoTypeSelect").onchange = async (e) => {
        activeVoType = e.target.value;
        await renderSubContent(bodyEl, window.GameCore.getPlayer());
      };
      document.getElementById("dpVoRoleSelect").onchange = async (e) => {
        activeVoRole = e.target.value;
        await renderSubContent(bodyEl, window.GameCore.getPlayer());
      };
      document.getElementById("dpVoSearch").oninput = async (e) => {
        voSearch = e.target.value;
        const pos = e.target.selectionStart;
        await renderSubContent(bodyEl, window.GameCore.getPlayer());
        const inp = document.getElementById("dpVoSearch");
        if (inp) { inp.focus(); inp.setSelectionRange(pos, pos); }
      };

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
