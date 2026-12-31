import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


SEARCH_URL = "https://search.rcsb.org/rcsbsearch/v2/query"
DOWNLOAD_URL = "https://files.rcsb.org/download/{}.{}"
MAX_RESULTS = 10


def make_filter(attribute: str, operator: str, value: str) -> dict:
    return {
        "type": "terminal",
        "service": "text",
        "parameters": {
            "attribute": attribute,
            "operator": operator,
            "value": value,
        },
    }


def search_entries(organism: str, protein: str, method: str) -> list:
    filters = []
    if organism:
        filters.append(
            make_filter(
                "rcsb_entity_source_organism.ncbi_scientific_name",
                "exact_match",
                organism,
            )
        )
    if protein:
        filters.append(
            make_filter(
                "rcsb_polymer_entity.pdbx_description",
                "contains_words",
                protein,
            )
        )
    if method:
        filters.append(make_filter("exptl.method", "exact_match", method))

    if not filters:
        raise SystemExit("検索条件を少なくとも1つ入力してください。")

    query = filters[0] if len(filters) == 1 else {
        "type": "group",
        "logical_operator": "and",
        "nodes": filters,
    }
    request_data = {
        "query": query,
        "request_options": {
            "paginate": {"start": 0, "rows": MAX_RESULTS},
            "results_content_type": ["experimental"],
        },
        "return_type": "entry",
    }
    request = Request(
        SEARCH_URL,
        data=json.dumps(request_data).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=30) as response:
            if response.status == 204:
                return []
            search_data = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError) as error:
        raise SystemExit(f"RCSB PDBの検索に失敗しました: {error}") from error

    return search_data.get("result_set", [])


def download_structure(pdb_id: str) -> Path:
    # PDB形式が提供されていない構造はmmCIF形式で保存する
    for extension in ("pdb", "cif"):
        request = Request(DOWNLOAD_URL.format(pdb_id, extension))
        try:
            with urlopen(request, timeout=30) as response:
                structure_data = response.read()
        except HTTPError as error:
            if extension == "pdb" and error.code == 404:
                continue
            raise SystemExit(f"{pdb_id}のダウンロードに失敗しました: {error}") from error
        except (URLError, TimeoutError) as error:
            raise SystemExit(f"{pdb_id}のダウンロードに失敗しました: {error}") from error

        if not structure_data:
            raise SystemExit(f"{pdb_id}の構造データが空です。")

        output_file = Path(__file__).with_name(f"{pdb_id.lower()}.{extension}")
        output_file.write_bytes(structure_data)
        return output_file

    raise SystemExit(f"{pdb_id}はPDB形式・mmCIF形式のどちらでも取得できませんでした。")


def main() -> None:
    # 空欄にした項目は検索条件に含めない
    organism = input(
        "生物種の学名 (例: Oryctolagus cuniculus、空欄可): "
    ).strip()
    protein = input("タンパク質名・キーワード (空欄可): ").strip()
    method = input(
        "実験方法 (例: X-RAY DIFFRACTION、空欄可): "
    ).strip().upper()

    results = search_entries(organism, protein, method)
    if not results:
        raise SystemExit("条件に合う実験構造が見つかりませんでした。")

    print("\n検索結果:")
    for index, result in enumerate(results, start=1):
        print(f"{index}. {result['identifier']}")

    try:
        choice = int(input("\n取得する番号を入力してください: "))
    except ValueError as error:
        raise SystemExit("番号を入力してください。") from error

    if not 1 <= choice <= len(results):
        raise SystemExit(f"1から{len(results)}までの番号を入力してください。")

    pdb_id = results[choice - 1]["identifier"]
    output_file = download_structure(pdb_id)
    print(f"{pdb_id}を{output_file}に保存しました。")


if __name__ == "__main__":
    main()