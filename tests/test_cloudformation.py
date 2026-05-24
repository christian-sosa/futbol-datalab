from pathlib import Path

import yaml


class CloudFormationLoader(yaml.SafeLoader):
    pass


def _intrinsic(loader: CloudFormationLoader, node: yaml.Node) -> object:
    if isinstance(node, yaml.ScalarNode):
        return loader.construct_scalar(node)
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node)
    if isinstance(node, yaml.MappingNode):
        return loader.construct_mapping(node)
    raise TypeError(f"Nodo YAML no soportado: {type(node)}")


for tag in ["!Ref", "!Sub", "!GetAtt"]:
    CloudFormationLoader.add_constructor(tag, _intrinsic)


def _template() -> dict:
    return yaml.load(
        Path("infra/cloudformation/lakehouse-infra.yml").read_text(encoding="utf-8"),
        Loader=CloudFormationLoader,
    )


def test_cloudformation_crea_bucket_seguro_y_role_databricks() -> None:
    template = _template()
    resources = template["Resources"]

    assert resources["LakehouseBucket"]["Type"] == "AWS::S3::Bucket"
    assert "BucketEncryption" in resources["LakehouseBucket"]["Properties"]
    assert "VersioningConfiguration" in resources["LakehouseBucket"]["Properties"]
    assert resources["DatabricksUnityCatalogRole"]["Type"] == "AWS::IAM::Role"
    assert resources["LakehouseAccessPolicy"]["Type"] == "AWS::IAM::Policy"


def test_cloudformation_declara_parametros_y_outputs_para_unity_catalog() -> None:
    template = _template()

    assert "BucketName" in template["Parameters"]
    assert "LakehousePrefix" in template["Parameters"]
    assert "DatabricksUnityCatalogMasterRoleArn" in template["Parameters"]
    assert "ExternalId" in template["Parameters"]
    assert "UnityCatalogIamRoleArn" in template["Outputs"]
    assert "LakehouseBaseUri" in template["Outputs"]
    assert "StatsbombBaseUri" in template["Outputs"]
    assert "NegocioBaseUri" not in template["Outputs"]


def test_cloudformation_usa_trust_policy_compatible_con_unity_catalog() -> None:
    template = _template()
    trust = template["Resources"]["DatabricksUnityCatalogRole"]["Properties"][
        "AssumeRolePolicyDocument"
    ]
    principals = trust["Statement"][0]["Principal"]["AWS"]

    assert "DatabricksUnityCatalogMasterRoleArn" in str(principals)
    assert "DatabricksUnityCatalogRoleName" in str(principals)
    assert template["Parameters"]["ExternalId"]["Default"] == "0000"


def test_documentacion_recomienda_cloudformation_sin_camino_heredado() -> None:
    readme = Path("README.md").read_text(encoding="utf-8")
    cloud_setup = Path("docs/cloud_setup.md").read_text(encoding="utf-8")
    camino_heredado = "Crear S3/IAM con " + "Terra" + "form o " + "man" + "ual" + "mente"

    assert "infra/cloudformation/lakehouse-infra.yml" in readme
    assert "aws cloudformation deploy" in cloud_setup
    assert camino_heredado not in cloud_setup
