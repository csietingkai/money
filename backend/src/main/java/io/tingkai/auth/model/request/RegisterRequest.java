package io.tingkai.auth.model.request;

import lombok.Data;

@Data
public class RegisterRequest {
	private String name;
	private String pwd;
}
