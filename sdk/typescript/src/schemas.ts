// Generated from Gateway OpenAPI. Do not edit.
export const schema = {
  "securitySchemes": {
    "gatewayBearer": {
      "type": "http",
      "scheme": "bearer",
      "description": "Consumer application or agent credential mounted in the Gateway; never embed it in a browser. Provider authentication and per-user case ownership are enforced by the consumer application backend."
    }
  },
  "schemas": {
    "ErrorResponse": {
      "type": "object",
      "properties": {
        "error": {
          "type": "string",
          "maxLength": 64
        },
        "details": {},
        "billing": {
          "type": "string",
          "enum": [
            "NOT_CAPTURED",
            "UNKNOWN"
          ]
        },
        "retry_hint": {
          "type": "string"
        }
      },
      "required": [
        "error",
        "billing",
        "retry_hint"
      ]
    },
    "OpenCase": {
      "type": "object",
      "properties": {
        "subject_ref": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$"
        },
        "publisher_id": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$"
        },
        "offering_ids": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 3,
            "maxLength": 128,
            "pattern": "^[A-Za-z0-9_:-]+$"
          },
          "minItems": 0,
          "maxItems": 3
        },
        "purpose": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$"
        },
        "optional_offering_ids": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 3,
            "maxLength": 128,
            "pattern": "^[A-Za-z0-9_:-]+$"
          },
          "default": []
        },
        "locale": {
          "type": "string",
          "minLength": 2,
          "maxLength": 16
        },
        "program_ids": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 3,
            "maxLength": 128,
            "pattern": "^[A-Za-z0-9_:-]+$"
          },
          "maxItems": 3,
          "default": []
        },
        "hosted_consent": {
          "type": "boolean",
          "default": false,
          "description": "Send a private Opencheque approval link to the registered contact. The application can poll case status."
        }
      },
      "required": [
        "subject_ref",
        "purpose"
      ],
      "additionalProperties": false
    },
    "SelectConsent": {
      "type": "object",
      "properties": {
        "deselected": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 3,
            "maxLength": 128,
            "pattern": "^[A-Za-z0-9_:-]+$"
          },
          "default": []
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "VerifyCode": {
      "type": "object",
      "properties": {
        "code": {
          "type": "string",
          "pattern": "^[0-9]{6}$",
          "minLength": 6,
          "maxLength": 6
        }
      },
      "required": [
        "code"
      ],
      "additionalProperties": false
    },
    "VerifyCase": {
      "type": "object",
      "properties": {
        "idem": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$",
          "description": "Keep this key unchanged for retries of the same operation."
        }
      },
      "required": [
        "idem"
      ],
      "additionalProperties": false
    },
    "VerifyReference": {
      "type": "object",
      "properties": {
        "case_id": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$"
        },
        "idem": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$",
          "description": "Keep this key unchanged for retries of the same operation."
        }
      },
      "required": [
        "case_id",
        "idem"
      ],
      "additionalProperties": false
    },
    "EmailFallback": {
      "type": "object",
      "properties": {
        "idem": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$",
          "description": "Keep this key unchanged for retries of the same operation."
        },
        "contact_ref": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$"
        }
      },
      "required": [
        "idem",
        "contact_ref"
      ],
      "additionalProperties": false
    },
    "ContactSelection": {
      "type": "object",
      "properties": {
        "contact_ref": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$"
        }
      },
      "required": [
        "contact_ref"
      ],
      "additionalProperties": false
    },
    "Delivery": {
      "type": "object",
      "properties": {
        "medium": {
          "type": "string",
          "enum": [
            "PHONE",
            "EMAIL"
          ]
        },
        "sends_remaining": {
          "type": "integer",
          "minimum": 0,
          "maximum": 3
        },
        "email_fallback_at": {
          "type": "integer",
          "format": "int64"
        },
        "resend_at": {
          "type": "integer",
          "format": "int64"
        }
      },
      "required": [
        "medium",
        "sends_remaining"
      ]
    },
    "CaseOpened": {
      "type": "object",
      "properties": {
        "case_id": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$"
        },
        "case_handle": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$"
        },
        "status": {
          "type": "string",
          "enum": [
            "OPEN",
            "AWAITING_PROVIDER"
          ]
        },
        "expires_at": {
          "type": "integer",
          "format": "int64"
        },
        "selection": {
          "$ref": "#/components/schemas/ProgramSelection"
        }
      },
      "required": [
        "case_id",
        "case_handle",
        "status",
        "expires_at"
      ]
    },
    "CaseStatus": {
      "type": "object",
      "properties": {
        "case_id": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$"
        },
        "status": {
          "type": "string"
        },
        "authorization_id": {
          "type": "string"
        },
        "delivery": {
          "anyOf": [
            {
              "$ref": "#/components/schemas/Delivery"
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "case_id",
        "status"
      ]
    },
    "ConsentReview": {
      "type": "object",
      "properties": {
        "case_id": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$"
        },
        "status": {
          "type": "string"
        },
        "publisher_id": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$"
        },
        "purpose": {
          "type": "string"
        },
        "locale": {
          "anyOf": [
            {
              "type": "string"
            },
            {
              "type": "null"
            }
          ]
        },
        "notice": {
          "anyOf": [
            {
              "type": "string"
            },
            {
              "type": "null"
            }
          ]
        },
        "contact_kind": {
          "type": "string",
          "enum": [
            "PHONE",
            "EMAIL"
          ]
        },
        "contact_hint": {
          "type": "string"
        },
        "selected": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "optional": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "delivery": {
          "anyOf": [
            {
              "$ref": "#/components/schemas/Delivery"
            },
            {
              "type": "null"
            }
          ]
        },
        "lawful_basis": {
          "anyOf": [
            {
              "type": "string"
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "case_id",
        "status",
        "publisher_id",
        "purpose",
        "locale",
        "notice",
        "contact_kind",
        "contact_hint",
        "selected",
        "optional",
        "delivery"
      ]
    },
    "VerificationItem": {
      "oneOf": [
        {
          "$ref": "#/components/schemas/AnsweredItem"
        },
        {
          "$ref": "#/components/schemas/UnavailableItem"
        }
      ],
      "discriminator": {
        "propertyName": "status",
        "mapping": {
          "ANSWERED": "#/components/schemas/AnsweredItem",
          "UNAVAILABLE": "#/components/schemas/UnavailableItem"
        }
      }
    },
    "AnsweredItem": {
      "type": "object",
      "properties": {
        "offering_id": {
          "type": "string"
        },
        "status": {
          "type": "string",
          "enum": [
            "ANSWERED"
          ]
        },
        "outputs": {
          "type": "object",
          "additionalProperties": {
            "type": "string"
          }
        },
        "receipt_id": {
          "type": "string"
        },
        "receipt": {
          "type": "string"
        }
      },
      "required": [
        "offering_id",
        "status",
        "outputs",
        "receipt_id",
        "receipt"
      ]
    },
    "UnavailableItem": {
      "type": "object",
      "properties": {
        "offering_id": {
          "type": "string"
        },
        "status": {
          "type": "string",
          "enum": [
            "UNAVAILABLE"
          ]
        },
        "error": {
          "type": "string"
        }
      },
      "required": [
        "offering_id",
        "status",
        "error"
      ]
    },
    "Verification": {
      "type": "object",
      "properties": {
        "case_id": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9_:-]+$"
        },
        "publisher_id": {
          "type": "string"
        },
        "items": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/VerificationItem"
          }
        },
        "charged_minor": {
          "type": "integer",
          "format": "int64",
          "minimum": 0,
          "maximum": 3000000000
        },
        "unavailable_items": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "case_id",
        "publisher_id",
        "items",
        "charged_minor"
      ]
    },
    "Offering": {
      "type": "object",
      "properties": {
        "id": {
          "type": "string"
        },
        "publisher_id": {
          "type": "string"
        },
        "claim": {
          "type": "string"
        },
        "price_minor": {
          "type": "integer",
          "format": "int64"
        },
        "currency": {
          "type": "string"
        },
        "consent_required": {
          "type": "boolean"
        },
        "consent_level": {
          "type": "string"
        },
        "media": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "purposes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "eligible": {
          "type": "boolean"
        },
        "eligible_purposes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "availability": {
          "type": "string"
        }
      },
      "required": [
        "id",
        "publisher_id",
        "claim",
        "price_minor",
        "currency",
        "consent_required",
        "consent_level",
        "media",
        "purposes",
        "eligible",
        "eligible_purposes",
        "availability"
      ]
    },
    "ProgramItem": {
      "type": "object",
      "properties": {
        "id": {
          "type": "string"
        },
        "claim": {
          "type": "string"
        },
        "version": {
          "type": "string"
        },
        "required": {
          "type": "boolean"
        }
      },
      "required": [
        "id",
        "claim",
        "version",
        "required"
      ],
      "additionalProperties": false
    },
    "Program": {
      "type": "object",
      "properties": {
        "id": {
          "type": "string"
        },
        "name": {
          "type": "string"
        },
        "purpose": {
          "type": "string"
        },
        "items": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/ProgramItem"
          },
          "minItems": 1,
          "maxItems": 3
        }
      },
      "required": [
        "id",
        "name",
        "purpose",
        "items"
      ],
      "additionalProperties": false
    },
    "SignedProgram": {
      "type": "object",
      "properties": {
        "document": {
          "$ref": "#/components/schemas/Program"
        },
        "manifest": {
          "type": "string"
        },
        "environment": {
          "type": "string"
        },
        "consumer_id": {
          "type": "string"
        },
        "publisher_id": {
          "type": "string"
        },
        "local_id": {
          "type": "string"
        }
      },
      "required": [
        "document",
        "manifest",
        "environment"
      ],
      "additionalProperties": false
    },
    "ProgramSelection": {
      "type": "object",
      "properties": {
        "offering_ids": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "optional_offering_ids": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "program_ids": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "offering_ids",
        "optional_offering_ids",
        "program_ids"
      ],
      "additionalProperties": false
    },
    "Catalogue": {
      "type": "object",
      "properties": {
        "environment": {
          "type": "string"
        },
        "offerings": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/Offering"
          }
        },
        "programs": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/SignedProgram"
          }
        }
      },
      "required": [
        "environment",
        "offerings"
      ]
    },
    "ReleaseEntry": {
      "type": "object",
      "properties": {
        "sequence": {
          "type": "integer",
          "format": "int64"
        },
        "previous_hash": {
          "type": "string"
        },
        "registration_digest": {
          "type": "string"
        },
        "release_manifest_digest": {
          "type": "string"
        },
        "publisher_id": {
          "type": "string"
        },
        "node_id": {
          "type": "string"
        },
        "recorded_at": {
          "type": "integer",
          "format": "int64"
        }
      },
      "required": [
        "sequence",
        "previous_hash",
        "registration_digest",
        "release_manifest_digest",
        "publisher_id",
        "node_id",
        "recorded_at"
      ],
      "additionalProperties": false
    },
    "ReleaseInclusion": {
      "type": "object",
      "properties": {
        "entry": {
          "$ref": "#/components/schemas/ReleaseEntry"
        },
        "checkpoint": {
          "type": "string"
        }
      },
      "required": [
        "entry",
        "checkpoint"
      ],
      "additionalProperties": false
    },
    "ReceiptEvidence": {
      "type": "object",
      "properties": {
        "receipt": {
          "type": "string"
        },
        "registration": {
          "type": "string"
        },
        "inclusion": {
          "$ref": "#/components/schemas/ReleaseInclusion"
        }
      },
      "required": [
        "receipt",
        "registration",
        "inclusion"
      ],
      "additionalProperties": false
    },
    "ProviderLink": {
      "type": "object",
      "properties": {
        "path": {
          "type": "string"
        },
        "expires_at": {
          "type": "integer",
          "format": "int64"
        }
      },
      "required": [
        "path",
        "expires_at"
      ],
      "additionalProperties": false
    },
    "ProviderBrand": {
      "type": "object",
      "properties": {
        "id": {
          "type": "string"
        },
        "name": {
          "type": "string"
        }
      },
      "required": [
        "id",
        "name"
      ],
      "additionalProperties": false
    },
    "ProviderGroups": {
      "type": "object",
      "properties": {
        "available": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/ProviderBrand"
          }
        },
        "not_yet_available": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/ProviderBrand"
          }
        },
        "not_listed": {
          "type": "boolean"
        }
      },
      "required": [
        "available",
        "not_yet_available",
        "not_listed"
      ],
      "additionalProperties": false
    },
    "ProviderOptionsRequest": {
      "type": "object",
      "properties": {
        "country": {
          "anyOf": [
            {
              "type": "string"
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "ProviderChoices": {
      "type": "object",
      "properties": {
        "country": {
          "anyOf": [
            {
              "type": "string"
            },
            {
              "type": "null"
            }
          ]
        },
        "providers": {
          "anyOf": [
            {
              "$ref": "#/components/schemas/ProviderGroups"
            },
            {
              "type": "null"
            }
          ]
        },
        "status": {
          "type": "string"
        },
        "locale": {
          "anyOf": [
            {
              "type": "string"
            },
            {
              "type": "null"
            }
          ]
        },
        "program": {
          "type": "string"
        }
      },
      "required": [
        "country",
        "providers",
        "status",
        "locale",
        "program"
      ],
      "additionalProperties": false
    },
    "ProviderChoice": {
      "type": "object",
      "properties": {
        "country": {
          "type": "string"
        },
        "brand_id": {
          "anyOf": [
            {
              "type": "string"
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "country",
        "brand_id"
      ],
      "additionalProperties": false
    },
    "ProviderSelected": {
      "type": "object",
      "properties": {
        "status": {
          "type": "string"
        }
      },
      "required": [
        "status"
      ],
      "additionalProperties": false
    }
  }
} as const;
