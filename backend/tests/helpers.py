from fixtures import uid

H1, H2, H3, H4, H5 = (str(uid(k)) for k in ("h1", "h2", "h3", "h4", "h5"))


def ids(response_json):
    return [r["hotel"]["id"] for r in response_json["results"]]
