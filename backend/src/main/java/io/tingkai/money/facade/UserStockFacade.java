package io.tingkai.money.facade;

import java.text.MessageFormat;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import io.tingkai.base.model.exception.AlreadyExistException;
import io.tingkai.base.model.exception.FieldMissingException;
import io.tingkai.base.model.exception.NotExistException;
import io.tingkai.base.util.BaseAppUtil;
import io.tingkai.money.constant.DatabaseConstant;
import io.tingkai.money.constant.MessageConstant;
import io.tingkai.money.dao.UserStockDao;
import io.tingkai.money.entity.UserStock;
import lombok.extern.slf4j.Slf4j;

@Service
@Slf4j
public class UserStockFacade {

	@Autowired
	private UserStockDao userStockDao;

	public List<UserStock> queryAll() {
		List<UserStock> entities = this.userStockDao.findAll();
		if (entities.size() == 0) {
			log.trace(MessageFormat.format(MessageConstant.QUERY_NO_DATA, DatabaseConstant.TABLE_USER_STOCK));
		}
		return entities;
	}

	public List<UserStock> queryByUserId(UUID userId) {
		List<UserStock> entities = this.userStockDao.findByUserId(userId);
		if (entities.size() == 0) {
			log.trace(MessageFormat.format(MessageConstant.QUERY_NO_DATA, DatabaseConstant.TABLE_USER_STOCK));
		}
		return entities;
	}

	public UserStock query(UUID id, UUID userId) throws NotExistException {
		Optional<UserStock> optional = this.userStockDao.findByIdAndUserId(id, userId);
		if (optional.isEmpty()) {
			log.trace(MessageFormat.format(MessageConstant.QUERY_NO_DATA, DatabaseConstant.TABLE_USER_STOCK));
			throw new NotExistException();
		}
		return optional.get();
	}

	public UserStock queryByUserIdAndStockCode(UUID userId, String stockCode) {
		Optional<UserStock> optional = this.userStockDao.findByUserIdAndStockCode(userId, stockCode);
		if (optional.isEmpty()) {
			log.trace(MessageFormat.format(MessageConstant.QUERY_NO_DATA, DatabaseConstant.TABLE_USER_STOCK));
		}
		return optional.get();
	}

	public UserStock insert(UserStock entity) throws AlreadyExistException, FieldMissingException {
		if (!BaseAppUtil.isAllPresent(entity, entity.getUserId(), entity.getStockCode(), entity.getAmount())) {
			throw new FieldMissingException();
		}
		Optional<UserStock> optional = this.userStockDao.findByUserIdAndStockCode(entity.getUserId(), entity.getStockCode());
		if (optional.isPresent()) {
			throw new AlreadyExistException();
		}
		return this.userStockDao.save(entity);
	}

	public UserStock update(UserStock entity) throws NotExistException, FieldMissingException {
		if (!BaseAppUtil.isAllPresent(entity, entity.getId())) {
			throw new FieldMissingException();
		}
		Optional<UserStock> optional = this.userStockDao.findById(entity.getId());
		if (optional.isEmpty()) {
			throw new NotExistException();
		}
		UserStock updateEntity = optional.get();
		return this.userStockDao.save(updateEntity);
	}

	public void delete(UUID id) throws NotExistException {
		if (!BaseAppUtil.isAllPresent(id)) {
			throw new NotExistException();
		}
		Optional<UserStock> optional = this.userStockDao.findById(id);
		if (optional.isEmpty()) {
			throw new NotExistException();
		}
		this.userStockDao.delete(optional.get());
	}
}
