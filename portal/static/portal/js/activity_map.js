(function () {
    const mapNode = document.getElementById("activity-yandex-map");
    const pointsNode = document.getElementById("activity-map-points");
    const centerNode = document.getElementById("activity-map-center");

    if (!mapNode || !pointsNode || !centerNode) {
        return;
    }

    const points = JSON.parse(pointsNode.textContent || "[]");
    const center = JSON.parse(centerNode.textContent || "[60.597465, 56.838011]");
    const zoom = Number(mapNode.dataset.mapZoom || 4);
    const noticeNode = mapNode.querySelector(".activity-map-notice");

    function escapeHtml(value) {
        return String(value || "")
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }

    function showFallback(message) {
        mapNode.classList.remove("activity-map-ready");
        mapNode.classList.add("activity-map-error");
        if (message) {
            console.log(`Activity map fallback: ${message}`);
        }
    }

    function waitForYmaps3(timeoutMs) {
        const startedAt = Date.now();
        return new Promise((resolve, reject) => {
            function check() {
                if (window.ymaps3) {
                    resolve(window.ymaps3);
                    return;
                }
                if (Date.now() - startedAt >= timeoutMs) {
                    reject(new Error("Yandex Maps API не загрузился. Проверьте API-ключ, HTTP Referer и доступ к api-maps.yandex.ru."));
                    return;
                }
                window.setTimeout(check, 100);
            }
            check();
        });
    }

    function markerIcon(kind) {
        const icons = {
            service: "S",
            repair: "R",
            mine: "M",
            truck: "T",
        };
        return icons[kind] || icons.service;
    }

    function createMarker(point) {
        const marker = document.createElement("article");
        marker.className = `ymap-activity-marker label-${point.label_position || "right"}`;
        marker.tabIndex = 0;
        marker.style.setProperty("--marker-color", point.marker_color || "#f97316");
        marker.innerHTML = `
            <span class="ymap-activity-pin" aria-hidden="true">${markerIcon(point.marker_icon)}</span>
            <div class="ymap-activity-card">
                <strong>${escapeHtml(point.city)}</strong>
                ${point.region ? `<small>${escapeHtml(point.region)}</small>` : ""}
                <p><b>${escapeHtml(point.equipment_count)}</b> ед. техники</p>
                <span>${escapeHtml(point.equipment_types)}</span>
            </div>
        `;
        return marker;
    }

    async function initMap() {
        const ymaps3 = await waitForYmaps3(6000);
        await ymaps3.ready;
        const { YMap, YMapDefaultSchemeLayer, YMapDefaultFeaturesLayer, YMapMarker } = ymaps3;
        const map = new YMap(mapNode, {
            location: {
                center,
                zoom,
            },
            showScaleInCopyrights: true,
        }, [
            new YMapDefaultSchemeLayer({}),
            new YMapDefaultFeaturesLayer({}),
        ]);

        points.forEach((point) => {
            if (!Array.isArray(point.coordinates) || point.coordinates.length !== 2) {
                return;
            }
            map.addChild(new YMapMarker({ coordinates: point.coordinates }, createMarker(point)));
        });

        mapNode.classList.add("activity-map-ready");
        mapNode.classList.remove("activity-map-error");
        if (noticeNode) {
            noticeNode.hidden = true;
        }
    }

    initMap().catch((error) => {
        showFallback(error.message || "Проверьте API-ключ Yandex Maps, HTTP Referer и подключение к сети.");
    });
})();
