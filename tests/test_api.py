GOOD_LEAD = {
    "name": "Test Person",
    "platform": "linkedin",
    "post_text": "Looking for someone to build a website. Budget PKR 50000",
    "contact": "test@example.com",
    "city": "Lahore",
}


def add_lead(client, **changes):
    return client.post("/api/leads", json={**GOOD_LEAD, **changes})


def test_post_good_lead_returns_201_with_right_score(client):
    response = add_lead(client)
    assert response.status_code == 201
    lead = response.get_json()
    # looking for (40) + website (20) + budget (15) + contact (15) + city (10) = 100
    assert lead["score"] == 100
    assert lead["label"] == "hot"
    assert lead["status"] == "new"


def test_post_ignores_a_score_sent_by_the_browser(client):
    response = add_lead(client, score=1, label="cold")
    assert response.get_json()["score"] == 100
    assert response.get_json()["label"] == "hot"


def test_post_without_name_returns_400(client):
    response = add_lead(client, name="")
    assert response.status_code == 400
    assert "name is required." in response.get_json()["errors"]


def test_post_with_platform_tiktok_returns_400(client):
    response = add_lead(client, platform="tiktok")
    assert response.status_code == 400


def test_post_with_wrong_content_type_returns_400(client):
    response = client.post("/api/leads", data="name=x", content_type="text/plain")
    assert response.status_code == 400


def test_patch_with_status_maybe_returns_400(client):
    lead_id = add_lead(client).get_json()["id"]
    response = client.patch(f"/api/leads/{lead_id}", json={"status": "maybe"})
    assert response.status_code == 400


def test_patch_unknown_id_returns_404(client):
    response = client.patch("/api/leads/9999", json={"status": "won"})
    assert response.status_code == 404


def test_patch_changes_status_and_delete_removes_lead(client):
    lead_id = add_lead(client).get_json()["id"]

    response = client.patch(f"/api/leads/{lead_id}", json={"status": "contacted"})
    assert response.status_code == 200
    assert response.get_json()["status"] == "contacted"

    assert client.delete(f"/api/leads/{lead_id}").status_code == 204
    assert client.delete(f"/api/leads/{lead_id}").status_code == 404


def test_seed_saves_18_and_stats_are_9_hot_3_warm_6_cold(app, client):
    result = app.test_cli_runner().invoke(args=["seed"])
    assert "18 saved, 2 skipped" in result.output

    stats = client.get("/api/stats").get_json()
    assert stats["total"] == 18
    assert stats["by_label"] == {"hot": 9, "warm": 3, "cold": 6}


def test_filters_work_together(app, client):
    app.test_cli_runner().invoke(args=["seed"])
    leads = client.get("/api/leads?label=hot&platform=linkedin").get_json()
    assert len(leads) == 4
    assert all(l["label"] == "hot" and l["platform"] == "linkedin" for l in leads)
