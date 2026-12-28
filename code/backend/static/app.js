document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("[data-confirm]").forEach(function (element) {
    element.addEventListener("click", function (event) {
      if (!window.confirm(element.dataset.confirm)) {
        event.preventDefault();
      }
    });
  });

  // Dispatch: filter drivers by order's service area
  var orderSelect = document.querySelector("#id_order, [name='order']");
  var driverSelect = document.querySelector("#id_driver, [name='driver']");

  if (orderSelect && driverSelect) {
    orderSelect.addEventListener("change", function () {
      var orderId = orderSelect.value;
      if (!orderId) {
        driverSelect.innerHTML = '<option value="">请先选择订单</option>';
        return;
      }
      var url = "/dispatch/drivers-by-area/?order_id=" + encodeURIComponent(orderId);
      fetch(url)
        .then(function (resp) { return resp.json(); })
        .then(function (data) {
          driverSelect.innerHTML = "";
          if (data.drivers.length === 0) {
            driverSelect.innerHTML = '<option value="">该区域暂无可用司机</option>';
            return;
          }
          data.drivers.forEach(function (d) {
            var opt = document.createElement("option");
            opt.value = d.id;
            opt.textContent = d.name + " (" + d.plate + ") - " + d.station;
            driverSelect.appendChild(opt);
          });
        })
        .catch(function () {
          driverSelect.innerHTML = '<option value="">加载失败，请重试</option>';
        });
    });
  }

  // Order form: filter stations by service area (for admin/dispatcher)
  var areaSelect = document.querySelector("#id_service_area, [name='service_area']");
  var pickupSelect = document.querySelector("#id_pickup_station, [name='pickup_station']");
  var deliverySelect = document.querySelector("#id_delivery_station, [name='delivery_station']");
  var weightInput = document.querySelector("#id_weight_kg, [name='weight_kg']");
  var prioritySelect = document.querySelector("#id_priority, [name='priority']");
  var estimateBox = document.querySelector("#orderFeeEstimate");
  var isCustomer = document.body.dataset.userRole === "customer";

  if (areaSelect && (pickupSelect || deliverySelect)) {
    if (isCustomer) {
      // Customer: build city → district → station cascading
      buildCityCascade();
    } else {
      // Admin/dispatcher: service_area filters stations
      areaSelect.addEventListener("change", function () {
        var areaId = areaSelect.value;
        if (!areaId) {
          if (pickupSelect) pickupSelect.innerHTML = '<option value="">请先选择服务区域</option>';
          if (deliverySelect) deliverySelect.innerHTML = '<option value="">请先选择服务区域</option>';
          return;
        }
        var url = "/stations/by-area/?area_id=" + encodeURIComponent(areaId);
        fetch(url)
          .then(function (resp) { return resp.json(); })
          .then(function (data) {
            fillStationSelect(pickupSelect, data.stations);
            fillStationSelect(deliverySelect, data.stations);
            updateOrderEstimate();
          })
          .catch(function () {
            if (pickupSelect) pickupSelect.innerHTML = '<option value="">加载失败</option>';
            if (deliverySelect) deliverySelect.innerHTML = '<option value="">加载失败</option>';
          });
      });
      }
  }

  [pickupSelect, deliverySelect, weightInput, prioritySelect].forEach(function (element) {
    if (!element) return;
    element.addEventListener("change", updateOrderEstimate);
    element.addEventListener("input", updateOrderEstimate);
  });

  function fillStationSelect(sel, stations) {
    if (!sel) return;
    sel.innerHTML = "";
    if (stations.length === 0) {
      sel.innerHTML = '<option value="">该区域暂无站点</option>';
      return;
    }
    stations.forEach(function (s) {
      var opt = document.createElement("option");
      opt.value = s.id;
      opt.textContent = s.name + " (" + s.address + ")";
      sel.appendChild(opt);
    });
  }

  function buildCityCascade() {
    if (areaSelect) {
      // Auto-set service_area when pickup station changes
      pickupSelect.addEventListener("change", function () {
        var selectedOpt = pickupSelect.selectedOptions[0];
        if (selectedOpt && selectedOpt.dataset.areaId) {
          areaSelect.value = selectedOpt.dataset.areaId;
        }
      });
    }

    // Fetch cities and build cascading dropdowns
    fetch("/stations/cities/")
      .then(function (resp) { return resp.json(); })
      .then(function (data) {
        buildCascadeFor("pickup", data.cities);
        buildCascadeFor("delivery", data.cities);
      })
      .catch(function () {});
  }

  function buildCascadeFor(prefix, cities) {
    var stationSel = document.querySelector("#id_" + prefix + "_station, [name='" + prefix + "_station']");
    if (!stationSel) return;

    var wrapper = document.createElement("div");
    wrapper.style.marginBottom = "14px";
    stationSel.parentNode.insertBefore(wrapper, stationSel);
    wrapper.appendChild(stationSel);

    // City dropdown
    var cityLabel = document.createElement("label");
    cityLabel.style.cssText = "display:block; font-weight:700; margin-bottom:6px;";
    cityLabel.textContent = (prefix === "pickup" ? "取货" : "收货") + "城市";
    var citySel = document.createElement("select");
    citySel.style.cssText = "width:100%; padding:8px 12px; border:1px solid #d1d5db; border-radius:6px; font-size:14px; margin-bottom:10px;";
    citySel.innerHTML = '<option value="">请选择城市</option>';
    cities.forEach(function (c) {
      var opt = document.createElement("option");
      opt.value = c;
      opt.textContent = c;
      citySel.appendChild(opt);
    });

    // District dropdown
    var districtLabel = document.createElement("label");
    districtLabel.style.cssText = "display:block; font-weight:700; margin-bottom:6px;";
    districtLabel.textContent = (prefix === "pickup" ? "取货" : "收货") + "区县";
    var districtSel = document.createElement("select");
    districtSel.style.cssText = "width:100%; padding:8px 12px; border:1px solid #d1d5db; border-radius:6px; font-size:14px; margin-bottom:10px;";
    districtSel.innerHTML = '<option value="">请先选择城市</option>';
    districtSel.disabled = true;

    // Station label
    var stnLabel = document.createElement("label");
    stnLabel.style.cssText = "display:block; font-weight:700; margin-bottom:6px;";
    stnLabel.textContent = (prefix === "pickup" ? "取货" : "收货") + "站点";
    stnLabel.htmlFor = stationSel.id || "";

    wrapper.insertBefore(stnLabel, stationSel);
    wrapper.insertBefore(districtSel, stnLabel);
    wrapper.insertBefore(districtLabel, districtSel);
    wrapper.insertBefore(citySel, districtLabel);
    wrapper.insertBefore(cityLabel, citySel);

    // Hide original field label if it exists
    var origLabel = document.querySelector("label[for='" + (stationSel.id || "") + "']");
    if (origLabel) origLabel.style.display = "none";

    // Events
    citySel.addEventListener("change", function () {
      var city = citySel.value;
      districtSel.innerHTML = '<option value="">加载中...</option>';
      districtSel.disabled = !city;
      stationSel.innerHTML = '<option value="">请先选择区县</option>';
      if (!city) {
        districtSel.innerHTML = '<option value="">请先选择城市</option>';
        return;
      }
      fetch("/stations/districts/?city=" + encodeURIComponent(city))
        .then(function (resp) { return resp.json(); })
        .then(function (data) {
          districtSel.innerHTML = '<option value="">请选择区县</option>';
          data.districts.forEach(function (d) {
            var opt = document.createElement("option");
            opt.value = d;
            opt.textContent = d;
            districtSel.appendChild(opt);
          });
        })
        .catch(function () {
          districtSel.innerHTML = '<option value="">加载失败</option>';
        });
    });

    districtSel.addEventListener("change", function () {
      var city = citySel.value;
      var district = districtSel.value;
      stationSel.innerHTML = '<option value="">加载中...</option>';
      if (!city || !district) {
        stationSel.innerHTML = '<option value="">请先选择区县</option>';
        return;
      }
      var stationUrl = "/stations/by-city-district/?city=" + encodeURIComponent(city) + "&district=" + encodeURIComponent(district);
      if (prefix === "delivery" && pickupSelect && pickupSelect.value) {
        stationUrl += "&exclude_station=" + encodeURIComponent(pickupSelect.value);
      }
      fetch(stationUrl)
        .then(function (resp) { return resp.json(); })
        .then(function (data) {
          stationSel.innerHTML = '<option value="">请选择站点</option>';
          if (data.stations.length === 0) {
            stationSel.innerHTML = '<option value="">该区域暂无站点</option>';
            return;
          }
          data.stations.forEach(function (s) {
            var opt = document.createElement("option");
            opt.value = s.id;
            opt.textContent = s.name + " (" + s.address + ")";
            opt.dataset.areaId = s.area_id;
            stationSel.appendChild(opt);
          });
          updateOrderEstimate();
        })
        .catch(function () {
          stationSel.innerHTML = '<option value="">加载失败</option>';
        });
    });
  }

  function updateOrderEstimate() {
    if (!estimateBox || !pickupSelect || !deliverySelect || !weightInput || !prioritySelect) return;
    var pickupId = pickupSelect.value;
    var deliveryId = deliverySelect.value;
    var weight = weightInput.value;
    var priority = prioritySelect.value;
    if (!pickupId || !deliveryId || !weight || Number(weight) <= 0) {
      estimateBox.textContent = "请选择取货站点、收货站点、重量和优先级后自动生成距离与费用。";
      return;
    }
    var url = "/orders/estimate/?pickup_station=" + encodeURIComponent(pickupId)
      + "&delivery_station=" + encodeURIComponent(deliveryId)
      + "&weight_kg=" + encodeURIComponent(weight)
      + "&priority=" + encodeURIComponent(priority);
    fetch(url)
      .then(function (resp) { return resp.json(); })
      .then(function (data) {
        if (!data.ready) {
          estimateBox.textContent = "请选择完整站点和重量后自动生成距离与费用。";
          return;
        }
        estimateBox.textContent = "自动估算距离：" + data.distance_km + " km，预计费用：¥" + data.estimated_fee;
      })
      .catch(function () {
        estimateBox.textContent = "距离和费用估算失败，请重新选择站点。";
      });
  }
});
