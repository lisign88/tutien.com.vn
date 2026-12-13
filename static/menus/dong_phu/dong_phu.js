// Cành Frontend: Menu Động Phủ (Tu Luyện & Đột Phá 30 Cảnh Giới)
(() => {
  let autoTimer = null;
  let lastBanner = "Hãy nhấn vào Linh Cầu để bắt đầu hấp thu thiên địa linh khí.";

  function stopAuto() {
    if (autoTimer) {
      clearInterval(autoTimer);
      autoTimer = null;
    }
    const btn = document.getElementById("dpBtnAuto");
    if (btn) btn.textContent = "⏱️ Tự Động Tu Luyện: TẮT";
  }

  function updateControls(p) {
    if (!p) return;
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
      if (data.result.event === "ky_ngo") window.GameCore.showToast("✨ Kỳ ngộ đốn ngộ!");
      if (data.player.can_breakthrough && autoTimer) {
        stopAuto();
        window.GameCore.showToast("⚡ Tu Vi đã viên mãn! Sẵn sàng Đột Phá!");
      }
      window.GameCore.refreshLogs();
    } catch (err) {
      window.GameCore.showToast(err.message);
      stopAuto();
    }
  }

  async function doBreakthrough(advanceMajor) {
    try {
      const data = await window.GameAPI.request("/dong-phu/breakthrough", {
        method: "POST",
        body: JSON.stringify({ advance_major: advanceMajor }),
      });
      lastBanner = data.result.message;
      const banner = document.getElementById("dpEventBanner");
      if (banner) banner.textContent = lastBanner;
      window.GameCore.updatePlayer(data.player);
      window.GameCore.showToast(
        data.result.success ? `🎉 Đột phá thành công: ${data.result.new_realm}!` : "💥 Đột phá thất bại!"
      );
      window.GameCore.refreshLogs();
    } catch (err) {
      window.GameCore.showToast(err.message);
    }
  }

  function render(container, player) {
    container.innerHTML = `
      <div class="cultivation-stage">
        <div id="dpQiOrb" class="qi-orb">
          <div class="qi-ring"></div>
          <div class="qi-core">
            <span>Bế Quan</span>
            <small>Nhấn để thổ nạp</small>
          </div>
        </div>

        <div id="dpStageInfo" class="dp-stage-info"></div>

        <div class="cultivate-controls">
          <button id="dpBtnCultivate" class="btn btn-jade">🌿 Hấp Thu Linh Khí</button>
          <button id="dpBtnAuto" class="btn btn-ghost">⏱️ Tự Động Tu Luyện: ${autoTimer ? "BẬT" : "TẮT"}</button>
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
    document.getElementById("dpBtnBreakStage").onclick = () => doBreakthrough(false);
    document.getElementById("dpBtnBreakMajor").onclick = () => doBreakthrough(true);

    updateControls(player);
  }

  window.GameCore.registerMenu("dong_phu", {
    render,
    onPlayerUpdate: updateControls,
    onLeave: stopAuto,
  });
})();
